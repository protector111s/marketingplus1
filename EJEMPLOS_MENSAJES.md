# 📝 EJEMPLOS DE MENSAJES SMS

## 1. Mensaje Simple (Sin variables)
```
Hola, te recordamos tu saldo pendiente. Comunícate al 300-123-4567 para más información.
```

## 2. Mensaje con Nombre
```
Hola {nombre}, te saludamos desde nuestra empresa. Tienes información importante esperando.
```

## 3. Mensaje de Cobranza Completo
```
Hola {nombre}, te recordamos tu saldo pendiente de ${deuda}. Ubicación: {ciudad}. Paga antes del {fecha_vencimiento}. Comunícate: 300-123-4567
```

## 4. Mensaje de Marketing
```
{nombre}, aprovecha 50% de descuento en {ciudad}. Válido hasta {fecha_vencimiento}. Más info: 300-123-4567
```

## 5. Mensaje de Recordatorio
```
Estimado/a {nombre}, tu cita en {ciudad} está programada para {fecha_vencimiento}. Confirma al 300-123-4567
```

## 6. Mensaje de Factura
```
{nombre}, tu factura de ${deuda} está disponible. Descárgala en: bit.ly/factura o comunícate: 300-123-4567
```

## 7. Mensaje de Promoción
```
¡Hola {nombre}! Solo en {ciudad}: Paga ${deuda} y obtén 20% extra. Hasta {fecha_vencimiento}. Info: 300-123-4567
```

## ⚠️ REGLAS IMPORTANTES:

1. **Longitud**: 
   - 1 SMS = 160 caracteres
   - 2 SMS = 306 caracteres
   - 3 SMS = 459 caracteres

2. **Variables**:
   - Usa `{nombre_columna}` para cualquier columna de tu archivo
   - Si no existe la columna, se queda como `{nombre_columna}`
   - No hay límite de variables

3. **Formato**:
   - Evita emojis (pueden contar doble)
   - Usa URLs cortas (bit.ly)
   - Incluye siempre un número de contacto

4. **Buenas Prácticas**:
   - Sé claro y conciso
   - Incluye call-to-action (llama, descarga, paga)
   - Personaliza con nombre siempre que sea posible
   - Incluye fecha límite si aplica
