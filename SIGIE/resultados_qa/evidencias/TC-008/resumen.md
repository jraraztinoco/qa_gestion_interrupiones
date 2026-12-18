# TC-008 — Un inicio de sesión correcto reinicia el contador de fallos

- **Trazabilidad:** HU-011/CA6
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.02 s
- **Pasos:** 1. 4 fallos. 2. Login correcto. 3. 4 fallos. 4. Login correcto
- **Datos:** despachador1
- **Resultado esperado:** Ninguna cuenta bloqueada; ambos logins correctos HTTP 200
- **Resultado obtenido:** HTTP 200 y 200
- **Llamadas registradas:** 10 (ver `request_response.json`; tokens y claves enmascarados)
