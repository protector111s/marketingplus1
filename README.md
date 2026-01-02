# 📱 Goleador SMS Marketing Pro

Sistema profesional de envío masivo de SMS con ruta corta para Colombia.

## 🚀 Características Principales

### ✅ Lo que hace tu aplicación:

1. **Envío Masivo Flexible**
   - ✅ Solo requiere columna `numero` (obligatorio)
   - ✅ Columnas adicionales opcionales: `nombre`, `deuda`, `ciudad`, etc.
   - ✅ Variables dinámicas personalizables con `{nombre_columna}`

2. **Validación Inteligente**
   - Valida números colombianos (10 dígitos, inicia con 3)
   - Acepta formatos: `3001234567` o `573001234567`
   - Filtra automáticamente números inválidos

3. **Múltiples Formatos**
   - CSV (comas o punto y coma)
   - TXT (tab o comas)
   - Excel (.xls, .xlsx)

4. **Dashboard en Tiempo Real**
   - Total de SMS enviados
   - SMS fallidos
   - Tasa de éxito
   - Último envío

5. **Sistema de Pruebas**
   - Envía SMS individuales para probar
   - Historial de últimos 100 envíos

## 📋 Formato de Archivo

### Formato Mínimo (Solo números):
```csv
numero
3001234567
3109876543
3201122334
```

### Formato Completo (Con variables):
```csv
numero,nombre,deuda,ciudad
3001234567,Juan Pérez,150000,Bogotá
3109876543,María López,250000,Medellín
3201122334,Carlos Ruiz,180000,Cali
```

## ✉️ Personalización de Mensajes

### Ejemplo 1: Mensaje simple
```
Hola, te recordamos tu saldo pendiente. Comunícate al 300-123-4567.
```

### Ejemplo 2: Con variables
```
Hola {nombre}, tu deuda actual es de ${deuda}. 
Ubicación: {ciudad}. 
Paga antes del 31 de diciembre.
```

### Variables disponibles:
- Cualquier columna de tu archivo se puede usar como `{nombre_columna}`
- Si una variable no existe, se deja sin reemplazar
- No hay límite de variables

## 🔧 Instalación Local

### 1. Clona el repositorio
```bash
git clone tu-repositorio.git
cd goleador-sms-marketing
```

### 2. Instala dependencias
```bash
pip install -r requirements.txt
```

### 3. Ejecuta la aplicación
```bash
python app.py
```

### 4. Abre en el navegador
```
http://localhost:5000
```

## ☁️ Deploy en Render

### Opción 1: Deploy Automático (Recomendado)
1. Sube tu código a GitHub
2. Conecta Render con tu repositorio
3. Render detectará automáticamente `render.yaml`
4. Click en "Deploy"

### Opción 2: Deploy Manual
1. En Render.com, crea nuevo "Web Service"
2. Conecta tu repositorio
3. Configuración:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn --bind 0.0.0.0:$PORT app:app`
   - **Environment**: Python 3

## 📊 API Endpoints

### GET `/`
Página principal con interfaz web

### POST `/enviar`
Envío masivo de SMS
```json
// FormData
{
  "archivo": "archivo.csv",
  "mensaje": "Hola {nombre}, tu deuda es ${deuda}"
}

// Response
{
  "status": "ok",
  "enviados": 95,
  "fallidos": 5,
  "total": 100,
  "duracion": 20.5
}
```

### POST `/test`
Envío de SMS individual de prueba
```json
// Request
{
  "numero": "3001234567",
  "mensaje": "Mensaje de prueba"
}

// Response
{
  "status": "ok",
  "message": "SMS enviado correctamente"
}
```

### GET `/stats`
Obtener estadísticas
```json
{
  "total_enviados": 150,
  "total_fallidos": 10,
  "ultimo_envio": "2024-12-18 14:30:22",
  "historial": [...]
}
```

### GET `/descargar-plantilla`
Descarga archivo CSV de ejemplo

## ⚙️ Configuración de la API

En `app.py`, líneas 15-19:
```python
apiaccount = "cs_p8bh8b"      # Tu cuenta
apipassword = "iGcMIQxT"      # Tu contraseña
senderid = "teddy"            # ID del remitente
url = "http://sms.yx19999.com:20003/sendsmsV2"
max_sms_per_second = 5.0      # Límite de velocidad
```

## 🔒 Límites y Velocidad

- **Velocidad**: 5 SMS por segundo (configurable)
- **Equivale a**: 300 SMS/minuto, 18,000 SMS/hora
- **Workers**: 10 threads concurrentes
- **Timeout**: 10 segundos por solicitud

## 📱 Formato de Números Válidos

✅ **Válidos**:
- `3001234567` (10 dígitos, inicia con 3)
- `573001234567` (con código de país)
- `310 987 6543` (con espacios, se limpian automáticamente)

❌ **Inválidos**:
- `300123456` (9 dígitos)
- `4001234567` (no inicia con 3)
- `12345` (muy corto)

## 🐛 Solución de Problemas

### Error: "Faltan columnas 'numero'"
- Verifica que tu archivo tenga una columna llamada exactamente `numero`
- El nombre debe estar en minúsculas
- No debe tener espacios antes/después

### Error: "Número inválido"
- Verifica que los números tengan 10 dígitos
- Deben iniciar con 3 (celulares colombianos)
- No uses guiones ni paréntesis

### SMS no se envían
- Verifica credenciales de API (`apiaccount`, `apipassword`)
- Revisa que la URL de la API esté activa
- Chequea logs en Render para ver respuesta de la API

### Error de memoria en Render
- Plan Free de Render tiene 512MB RAM
- Para archivos grandes (>10,000 números), considera plan pagado
- O divide el archivo en lotes más pequeños

## 📝 Changelog

### v2.0.0 (Actual)
- ✅ Solo requiere columna `numero`
- ✅ Variables dinámicas ilimitadas
- ✅ Validación de números colombianos
- ✅ Dashboard con estadísticas
- ✅ Sistema de pruebas individual
- ✅ Historial de envíos
- ✅ Soporte para Excel
- ✅ Mejor manejo de errores
- ✅ Interfaz moderna responsive

### v1.0.0 (Original)
- Requería columnas `numero` y `deuda`
- Solo 2 variables fijas
- Sin dashboard
- Sin validación de números

## 🤝 Soporte

Para problemas o dudas:
1. Revisa esta documentación
2. Verifica logs en Render
3. Prueba con SMS individual primero
4. Descarga plantilla de ejemplo

## 📄 Licencia

Uso libre para fines comerciales y personales.
