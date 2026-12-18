# TC-023 — Estado fuera de la lista es rechazado

- **Trazabilidad:** HU-007/CA5
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. PATCH estado = Explotada
- **Datos:** estado inválido
- **Resultado esperado:** HTTP 422
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); HTTP 422
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
