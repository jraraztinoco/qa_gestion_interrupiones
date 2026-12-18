# TC-062 — Fin igual o anterior al inicio

- **Trazabilidad:** HU-004/CA4
- **Prioridad RBT:** P3
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. fin = inicio. 2. fin = inicio - 1 h
- **Datos:** inicio +72 h
- **Resultado esperado:** Ambos HTTP 422
- **Resultado obtenido:** HTTP [422, 422]
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
