# TC-050 — Teléfono con formato inválido

- **Trazabilidad:** HU-001/CA5
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Reportar con teléfono de 8 dígitos, 10 dígitos, que empieza con 8 y con letras
- **Datos:** 98765432; 9876543210; 887654321; 9abcdefgh
- **Resultado esperado:** Todos HTTP 422
- **Resultado obtenido:** HTTP [422, 422, 422, 422]
- **Llamadas registradas:** 4 (ver `request_response.json`; tokens y claves enmascarados)
