# TC-003 — Cinco fallos consecutivos bloquean la cuenta

- **Trazabilidad:** HU-011/CA3
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. 5 logins con clave errónea. 2. Login con clave correcta
- **Datos:** despachador1
- **Resultado esperado:** Los 5 primeros HTTP 401; el sexto, aun con clave correcta, HTTP 423 CUENTA_BLOQUEADA
- **Resultado obtenido:** 5 fallos: [401, 401, 401, 401, 401]; sexto intento HTTP 423
- **Llamadas registradas:** 6 (ver `request_response.json`; tokens y claves enmascarados)
