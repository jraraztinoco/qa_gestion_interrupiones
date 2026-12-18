# TC-007 — Matriz rol–operación para endpoints de supervisión

- **Trazabilidad:** HU-011/CA5
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Operador y despachador piden /indicadores y /auditoria. 2. Operador pide /notificaciones
- **Datos:** operador1, despachador1
- **Resultado esperado:** Todas HTTP 403
- **Resultado obtenido:** HTTP [403, 403, 403, 403, 403]
- **Llamadas registradas:** 5 (ver `request_response.json`; tokens y claves enmascarados)
