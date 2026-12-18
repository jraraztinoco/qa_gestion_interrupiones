# TC-051 — Descripción de 200 caracteres sí, de 201 no

- **Trazabilidad:** HU-001/CA6
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. Reportar con 200 caracteres. 2. Con 201
- **Datos:** 200 y 201 caracteres (con tildes y emoji)
- **Resultado esperado:** HTTP 201 y luego HTTP 422
- **Resultado obtenido:** HTTP 201 y 422
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
