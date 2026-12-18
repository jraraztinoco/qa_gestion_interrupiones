# TC-074 — Hora estimada inválida o en estado/tipo no permitido

- **Trazabilidad:** HU-009/CA6
- **Prioridad RBT:** P3
- **Estado:** PASSED
- **Duración:** 0.02 s
- **Pasos:** 1. ETA pasada. 2. ETA +25 h. 3. ETA en Probable. 4. ETA en programada
- **Datos:** varios
- **Resultado esperado:** 422, 422, 409 ESTADO_INVALIDO y 409 OPERACION_NO_PERMITIDA
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); HTTP [422, 422, 409, 409]; códigos de error
- **Llamadas registradas:** 9 (ver `request_response.json`; tokens y claves enmascarados)
