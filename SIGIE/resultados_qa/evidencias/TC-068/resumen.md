# TC-068 — Una transición inválida no deja registro

- **Trazabilidad:** HU-012/CA5
- **Prioridad RBT:** P3
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Intentar Confirmada→Restablecida. 2. Ver auditoría
- **Datos:** AL-01
- **Resultado esperado:** HTTP 409 y 1 solo registro (creación)
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); HTTP 409, registros 1
- **Llamadas registradas:** 3 (ver `request_response.json`; tokens y claves enmascarados)
