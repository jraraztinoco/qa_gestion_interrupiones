# TC-041 — Suministro afectado ve SIN_SERVICIO y hora estimada en Lima

- **Trazabilidad:** HU-002/CA2
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Crear interrupción. 2. GET estado de 40010003
- **Datos:** 40010003
- **Resultado esperado:** SIN_SERVICIO, estado Confirmada, hora estimada con offset -05:00
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); {'estado_interrupcion': 'Confirmada', 'estado_servicio': 'SIN_SERVICIO', 'hora_estimada': '2026-12-17T23:40:23-05:00', 'suministro': '40010003', 'tipo': 'NO_PROGRAMADA'}; hora 2026-12-17T23:40:23-05:00
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
