# TC-044 — Suministro inexistente o con formato inválido

- **Trazabilidad:** HU-002/CA5
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. GET 99999999. 2. GET 1234567. 3. GET ABCDEFGH
- **Datos:** tres valores
- **Resultado esperado:** 404, 422 y 422
- **Resultado obtenido:** HTTP [404, 422, 422]
- **Llamadas registradas:** 3 (ver `request_response.json`; tokens y claves enmascarados)
