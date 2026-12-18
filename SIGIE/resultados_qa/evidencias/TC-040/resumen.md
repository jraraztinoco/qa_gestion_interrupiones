# TC-040 — Suministro sin interrupción está CON_SERVICIO

- **Trazabilidad:** HU-002/CA1
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. GET estado de 40010001
- **Datos:** 40010001
- **Resultado esperado:** CON_SERVICIO, sin hora estimada
- **Resultado obtenido:** {'estado_interrupcion': None, 'estado_servicio': 'CON_SERVICIO', 'hora_estimada': None, 'suministro': '40010001', 'tipo': None}
- **Llamadas registradas:** 1 (ver `request_response.json`; tokens y claves enmascarados)
