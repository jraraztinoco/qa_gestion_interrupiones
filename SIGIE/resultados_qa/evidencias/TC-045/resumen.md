# TC-045 — Interrupción Probable se muestra SIN_SERVICIO sin hora estimada

- **Trazabilidad:** HU-002/CA6
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Crear Probable. 2. GET estado de 40020004
- **Datos:** 40020004
- **Resultado esperado:** SIN_SERVICIO, estado Probable, hora_estimada null
- **Resultado obtenido:** {'estado_interrupcion': 'Probable', 'estado_servicio': 'SIN_SERVICIO', 'hora_estimada': None, 'suministro': '40020004', 'tipo': 'NO_PROGRAMADA'}
- **Llamadas registradas:** 4 (ver `request_response.json`; tokens y claves enmascarados)
