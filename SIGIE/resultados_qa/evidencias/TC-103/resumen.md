# TC-103 — El bloqueo de cuenta revoca los tokens ya emitidos

- **Trazabilidad:** HU-011/CA3 (reprueba FIND-08)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Iniciar sesión y guardar el token. 2. Cinco logins fallidos. 3. Usar el token anterior
- **Datos:** despachador1
- **Resultado esperado:** El token anterior responde HTTP 401 NO_AUTENTICADO
- **Resultado obtenido:** antes del bloqueo: HTTP 200; token anterior tras el bloqueo: HTTP 401
- **Llamadas registradas:** 8 (ver `request_response.json`; tokens y claves enmascarados)
