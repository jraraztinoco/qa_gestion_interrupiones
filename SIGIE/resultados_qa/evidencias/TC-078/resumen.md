# TC-078 — Despachador y operador no ven indicadores

- **Trazabilidad:** HU-010/CA4
- **Prioridad RBT:** P4
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. GET indicadores con despachador. 2. Con operador
- **Datos:** roles
- **Resultado esperado:** Ambos HTTP 403
- **Resultado obtenido:** HTTP [403, 403]
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
