# TC-058 — Sin token y rol operador no pueden crear

- **Trazabilidad:** HU-003/CA6
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. POST sin token. 2. POST con operador1
- **Datos:** AL-01
- **Resultado esperado:** HTTP 401 y HTTP 403
- **Resultado obtenido:** HTTP [401, 403]
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
