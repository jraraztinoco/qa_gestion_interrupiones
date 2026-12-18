# TC-009 — Intento de inyección en el usuario no concede acceso

- **Trazabilidad:** HU-011/CA2
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. Login con usuario "' OR '1'='1"
- **Datos:** usuario: ' OR '1'='1 ; clave: x
- **Resultado esperado:** HTTP 401, sin token
- **Resultado obtenido:** HTTP 401
- **Llamadas registradas:** 1 (ver `request_response.json`; tokens y claves enmascarados)
