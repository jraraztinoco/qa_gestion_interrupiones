# TC-055 — Hora estimada: pasada, 24 h y 24 h 1 min

- **Trazabilidad:** HU-003/CA3
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.02 s
- **Pasos:** 1. ETA = T0-1 min. 2. ETA = T0+24 h. 3. ETA = T0+24 h 1 min
- **Datos:** T0 = 2026-12-20 10:00 (Lima)
- **Resultado esperado:** 422, 201 y 422
- **Resultado obtenido:** HTTP [422, 201, 422]
- **Llamadas registradas:** 3 (ver `request_response.json`; tokens y claves enmascarados)
