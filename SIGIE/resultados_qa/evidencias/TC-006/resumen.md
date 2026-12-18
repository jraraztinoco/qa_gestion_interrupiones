# TC-006 — Operador no puede crear interrupciones

- **Trazabilidad:** HU-011/CA5
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. POST /api/interrupciones como operador
- **Datos:** AL-01, FALLA_EQUIPO, +3 h
- **Resultado esperado:** HTTP 403 SIN_PERMISO
- **Resultado obtenido:** HTTP 403
- **Llamadas registradas:** 1 (ver `request_response.json`; tokens y claves enmascarados)
