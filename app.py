from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
import requests
import hashlib
from datetime import datetime
import pytz
from concurrent.futures import ThreadPoolExecutor
import threading
import time
import re
import json
import os

app = Flask(__name__)

# Configuración de la API SMS
apiaccount = "cs_p8bh8b"
apipassword = "iGcMIQxT"
senderid = "teddy"
url = "http://sms.yx19999.com:20003/sendsmsV2"

# Configuración del Acortador de URLs
URL_ACORTADOR = os.environ.get('URL_ACORTADOR', 'http://localhost:5001')

def obtener_link_dinamico(campana_id):
    """Obtener link dinámico del acortador"""
    try:
        response = requests.get(
            f'{URL_ACORTADOR}/api/link-dinamico/{campana_id}',
            timeout=5
        )
        data = response.json()
        
        if data.get('status') == 'ok':
            return data['url_corta']
        else:
            print(f"⚠ Error obteniendo link: {data.get('message')}")
            return None
    except Exception as e:
        print(f"⚠ Error conectando con acortador: {e}")
        return None

# Control de tráfico - SISTEMA DE RÁFAGAS
# Envía 3 SMS sin espera, luego pausa de 1.5 segundos
sms_por_rafaga = 3  # Cantidad de SMS por ráfaga
pausa_entre_rafagas = 1.5  # Segundos de pausa entre ráfagas
contador_rafaga = {"count": 0}  # Contador compartido
rate_limit_lock = threading.Lock()  # Lock para control secuencial

# Sistema de procesamiento en background
proceso_activo = {
    "activo": False,
    "total": 0,
    "procesados": 0,
    "enviados": 0,
    "fallidos": 0,
    "inicio": None,
    "detalles": []
}
proceso_lock = threading.Lock()

# Almacenamiento de estadísticas (en producción usar base de datos)
stats = {
    "total_enviados": 0,
    "total_fallidos": 0,
    "ultimo_envio": None,
    "historial": []
}
stats_lock = threading.Lock()

def validar_numero_colombiano(numero):
    """Valida que el número sea colombiano (10 dígitos, inicia con 3)"""
    numero = str(numero).strip()
    numero = re.sub(r'\D', '', numero)  # Elimina caracteres no numéricos
    
    if len(numero) == 10 and numero.startswith('3'):
        return numero
    elif len(numero) == 12 and numero.startswith('57'):
        return numero[2:]  # Quita el prefijo 57
    else:
        return None

def generar_sign(apiaccount, apipassword):
    """Genera la firma MD5 requerida por la API"""
    zona = pytz.timezone("Asia/Shanghai")
    ahora = datetime.now(zona).strftime('%Y%m%d%H%M%S')
    texto = apiaccount + apipassword + ahora
    sign = hashlib.md5(texto.encode()).hexdigest()
    return sign, ahora

def reemplazar_variables(mensaje, row_data, link_dinamico=None):
    """Reemplaza todas las variables en el mensaje con datos de la fila"""
    mensaje_final = mensaje
    
    # Reemplaza cada columna disponible en el mensaje
    for columna, valor in row_data.items():
        placeholder = "{" + columna + "}"
        if placeholder in mensaje_final:
            mensaje_final = mensaje_final.replace(placeholder, str(valor))
    
    # NUEVO: Reemplazar variable {link} con URL dinámica del acortador
    if link_dinamico and '{link}' in mensaje_final:
        mensaje_final = mensaje_final.replace('{link}', link_dinamico)
    
    return mensaje_final

def enviar_sms(numero, mensaje, row_data=None, link_dinamico=None):
    """Envía un SMS individual con sistema de ráfagas (3 SMS + 1.5 seg pausa)"""
    # Si hay datos adicionales, reemplazar variables
    if row_data:
        mensaje_procesado = reemplazar_variables(mensaje, row_data, link_dinamico)
    else:
        mensaje_procesado = mensaje
        # Si solo hay link sin row_data
        if link_dinamico and '{link}' in mensaje_procesado:
            mensaje_procesado = mensaje_procesado.replace('{link}', link_dinamico)
    
    with rate_limit_lock:
        sign, fecha_actual = generar_sign(apiaccount, apipassword)
        
        params = {
            "account": apiaccount,
            "sign": sign,
            "datetime": fecha_actual
        }
        
        data = {
            "senderid": senderid,
            "numbers": "57" + numero,
            "content": mensaje_procesado
        }
        
        try:
            response = requests.post(url, params=params, json=data, timeout=10)
            resultado = response.json() if response.headers.get('content-type') == 'application/json' else {"text": response.text}
            
            print(f"✓ Enviado a {numero} => {resultado}")
            
            # Actualizar estadísticas globales
            with stats_lock:
                stats["total_enviados"] += 1
                stats["ultimo_envio"] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                stats["historial"].append({
                    "numero": numero,
                    "mensaje": mensaje_procesado[:50] + "..." if len(mensaje_procesado) > 50 else mensaje_procesado,
                    "estado": "exitoso",
                    "fecha": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    "hora": datetime.now().strftime('%H:%M:%S')
                })
                if len(stats["historial"]) > 100:
                    stats["historial"] = stats["historial"][-100:]
            
            # Actualizar progreso del proceso actual
            with proceso_lock:
                proceso_activo["procesados"] += 1
                proceso_activo["enviados"] += 1
            
            # SISTEMA DE RÁFAGAS: 3 SMS sin espera, luego 1.5 seg
            contador_rafaga["count"] += 1
            if contador_rafaga["count"] >= sms_por_rafaga:
                print(f"⏳ Ráfaga completada ({sms_por_rafaga} SMS). Esperando {pausa_entre_rafagas} segundos...")
                time.sleep(pausa_entre_rafagas)
                contador_rafaga["count"] = 0
            
            return {"success": True, "numero": numero, "response": resultado}
        
        except Exception as e:
            print(f"✗ Error en {numero}: {e}")
            
            # Actualizar estadísticas de error
            with stats_lock:
                stats["total_fallidos"] += 1
                stats["historial"].append({
                    "numero": numero,
                    "mensaje": mensaje_procesado[:50] + "..." if len(mensaje_procesado) > 50 else mensaje_procesado,
                    "estado": "fallido",
                    "error": str(e),
                    "fecha": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    "hora": datetime.now().strftime('%H:%M:%S')
                })
                if len(stats["historial"]) > 100:
                    stats["historial"] = stats["historial"][-100:]
            
            # Actualizar progreso del proceso actual
            with proceso_lock:
                proceso_activo["procesados"] += 1
                proceso_activo["fallidos"] += 1
            
            return {"success": False, "numero": numero, "error": str(e)}

@app.route("/", methods=["GET"])
def index():
    """Página principal"""
    return render_template("index.html")

@app.route("/stats", methods=["GET"])
def obtener_stats():
    """Endpoint para obtener estadísticas"""
    with stats_lock:
        return jsonify(stats)

@app.route("/progreso", methods=["GET"])
def obtener_progreso():
    """Endpoint para obtener el progreso del envío actual"""
    with proceso_lock:
        return jsonify(proceso_activo)

@app.route("/enviar", methods=["POST"])
def enviar():
    """Inicia el procesamiento de SMS en background"""
    archivo = request.files.get("archivo")
    mensaje = request.form.get("mensaje", "")
    campana_id = request.form.get("campana_id")  # NUEVO: ID de campaña del acortador
    
    # Verificar si ya hay un proceso activo
    with proceso_lock:
        if proceso_activo["activo"]:
            return jsonify({
                "status": "error", 
                "message": "Ya hay un envío en proceso. Espera a que termine."
            })
    
    if not archivo:
        return jsonify({"status": "error", "message": "No se recibió ningún archivo."})
    
    if not mensaje:
        return jsonify({"status": "error", "message": "El mensaje no puede estar vacío."})
    
    filename = archivo.filename.lower()

    try:
        # Leer archivo
        if filename.endswith(".csv"):
            df = pd.read_csv(archivo, dtype=str)
        elif filename.endswith(".txt"):
            df = pd.read_csv(archivo, sep="\t|,", engine="python", dtype=str)
        elif filename.endswith((".xls", ".xlsx")):
            df = pd.read_excel(archivo, dtype=str)
        else:
            return jsonify({
                "status": "error", 
                "message": "Formato no soportado. Use CSV, TXT o Excel."
            })

        # Verificar que exista la columna "numero"
        if "numero" not in df.columns:
            columnas_disponibles = ", ".join(df.columns.tolist())
            return jsonify({
                "status": "error", 
                "message": f"Falta la columna 'numero'. Columnas encontradas: {columnas_disponibles}"
            })

        # Limpiar dataframe
        df = df.fillna("")
        
        # Detectar variables en el mensaje (excluir {link} de la validación)
        variables_mensaje = re.findall(r'\{(\w+)\}', mensaje)
        columnas_faltantes = [var for var in variables_mensaje if var not in df.columns and var != "numero" and var != "link"]
        
        if columnas_faltantes:
            return jsonify({
                "status": "warning",
                "message": f"Advertencia: Variables {columnas_faltantes} no encontradas en el archivo.",
                "continuar": True
            })

        # Inicializar proceso
        with proceso_lock:
            proceso_activo["activo"] = True
            proceso_activo["total"] = len(df)
            proceso_activo["procesados"] = 0
            proceso_activo["enviados"] = 0
            proceso_activo["fallidos"] = 0
            proceso_activo["inicio"] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            proceso_activo["detalles"] = []

        # Función para procesar en background
        def procesar_en_background():
            try:
                # NUEVO: Control de rotación de links
                contador_mensajes = 0
                link_actual = None
                usar_link = '{link}' in mensaje and campana_id
                
                for idx, row in df.iterrows():
                    numero = validar_numero_colombiano(row["numero"])
                    
                    if not numero:
                        print(f"⚠ Número inválido en fila {idx + 1}: {row['numero']}")
                        with proceso_lock:
                            proceso_activo["procesados"] += 1
                            proceso_activo["fallidos"] += 1
                        continue
                    
                    # NUEVO: Obtener link dinámico si el mensaje contiene {link}
                    link_dinamico = None
                    if usar_link:
                        # Obtener nuevo link cada 15 mensajes o si no hay link
                        if contador_mensajes % 15 == 0 or link_actual is None:
                            link_dinamico = obtener_link_dinamico(campana_id)
                            if link_dinamico:
                                link_actual = link_dinamico
                                print(f"🔗 Nuevo link obtenido: {link_dinamico}")
                            else:
                                link_actual = None
                        else:
                            link_dinamico = link_actual
                    
                    # Convertir fila a diccionario
                    row_data = row.to_dict()
                    
                    # Enviar SMS con link dinámico
                    resultado = enviar_sms(numero, mensaje, row_data, link_dinamico)
                    
                    contador_mensajes += 1
                    
                    # Guardar detalle
                    with proceso_lock:
                        proceso_activo["detalles"].append(resultado)
                
                # Finalizar proceso
                with proceso_lock:
                    proceso_activo["activo"] = False
                    print(f"✅ Proceso finalizado: {proceso_activo['enviados']} enviados, {proceso_activo['fallidos']} fallidos")
                    
            except Exception as e:
                print(f"❌ Error en procesamiento background: {e}")
                with proceso_lock:
                    proceso_activo["activo"] = False

        # Iniciar thread en background
        thread = threading.Thread(target=procesar_en_background, daemon=True)
        thread.start()

        # Calcular tiempo estimado con sistema de ráfagas
        # 3 SMS sin espera + 1.5 segundos = aprox 0.5 seg por SMS promedio
        rafagas_totales = (len(df) + sms_por_rafaga - 1) // sms_por_rafaga
        tiempo_estimado_seg = (rafagas_totales * pausa_entre_rafagas) + (len(df) * 0.2)  # 0.2 seg por SMS
        tiempo_estimado_min = round(tiempo_estimado_seg / 60, 1)

        # Respuesta inmediata
        return jsonify({
            "status": "processing",
            "message": "Envío iniciado en segundo plano",
            "total": len(df),
            "estimado_minutos": tiempo_estimado_min,
            "info_velocidad": f"{sms_por_rafaga} SMS por ráfaga, {pausa_entre_rafagas}s de pausa"
        })

    except Exception as e:
        with proceso_lock:
            proceso_activo["activo"] = False
        return jsonify({
            "status": "error", 
            "message": f"Error al procesar: {str(e)}"
        })

@app.route("/test", methods=["POST"])
def test_sms():
    """Enviar SMS de prueba"""
    data = request.get_json()
    numero = validar_numero_colombiano(data.get("numero", ""))
    mensaje = data.get("mensaje", "")
    
    if not numero:
        return jsonify({"status": "error", "message": "Número inválido"})
    
    if not mensaje:
        return jsonify({"status": "error", "message": "Mensaje vacío"})
    
    resultado = enviar_sms(numero, mensaje)
    
    if resultado["success"]:
        return jsonify({"status": "ok", "message": "SMS enviado correctamente"})
    else:
        return jsonify({"status": "error", "message": f"Error: {resultado.get('error', 'Desconocido')}"})

@app.route("/descargar-plantilla", methods=["GET"])
def descargar_plantilla():
    """Descarga archivo de ejemplo"""
    plantilla = pd.DataFrame({
        "numero": ["3001234567", "3109876543", "3201122334"],
        "nombre": ["Juan Pérez", "María López", "Carlos Ruiz"],
        "deuda": ["150000", "250000", "180000"],
        "ciudad": ["Bogotá", "Medellín", "Cali"]
    })
    
    archivo_path = "/tmp/plantilla_sms.csv"
    plantilla.to_csv(archivo_path, index=False)
    
    return send_file(archivo_path, as_attachment=True, download_name="plantilla_sms.csv")

@app.route("/campanas-acortador", methods=["GET"])
def obtener_campanas_acortador():
    """Obtener campañas disponibles del acortador"""
    try:
        response = requests.get(f'{URL_ACORTADOR}/api/campanas', timeout=5)
        campanas = response.json()
        return jsonify({"status": "ok", "campanas": campanas})
    except Exception as e:
        print(f"⚠ Error obteniendo campañas: {e}")
        return jsonify({"status": "error", "campanas": []})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)