# TC-081 — UI: consultar suministro sin corte

- **Trazabilidad:** HU-002/CA1
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.51 s
- **Pasos:** 1. Abrir el portal. 2. Escribir 40010001. 3. Consultar
- **Datos:** 40010001
- **Resultado esperado:** El portal muestra CON_SERVICIO
- **Resultado obtenido:** portal muestra: 200 { "estado_interrupcion": null, "estado_servicio": "CON_SERVICIO", "hora_estimada": null, "suministro": "40
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
