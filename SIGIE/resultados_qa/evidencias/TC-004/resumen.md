# TC-004 — Token ausente o alterado es rechazado

- **Trazabilidad:** HU-011/CA4
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. GET /api/interrupciones sin token. 2. Con token alterado
- **Datos:** token = abc.def.ghi
- **Resultado esperado:** Ambos HTTP 401
- **Resultado obtenido:** HTTP 401 y 401
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
