# TC-048 — Suministro con formato inválido

- **Trazabilidad:** HU-001/CA3
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Reportar con 7 dígitos, 9 dígitos, letras, vacío, con espacios y numérico
- **Datos:** 1234567; 400100011; ABCDEFGH; ''; '4001 001'; 40010001 (número)
- **Resultado esperado:** Todos HTTP 422
- **Resultado obtenido:** HTTP [422, 422, 422, 422, 422, 422]
- **Llamadas registradas:** 6 (ver `request_response.json`; tokens y claves enmascarados)
