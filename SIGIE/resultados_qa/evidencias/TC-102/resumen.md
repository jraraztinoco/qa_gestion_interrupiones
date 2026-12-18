# TC-102 — Un usuario inexistente se bloquea igual que uno existente

- **Trazabilidad:** HU-011/CA3 (reprueba FIND-05)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Cinco logins de fantasma con clave errónea. 2. Sexto login
- **Datos:** fantasma / Clave#Mala1
- **Resultado esperado:** Los 5 primeros HTTP 401 y el sexto HTTP 423 CUENTA_BLOQUEADA, igual que para un usuario existente
- **Resultado obtenido:** 5 fallos: [401, 401, 401, 401, 401]; sexto intento HTTP 423
- **Llamadas registradas:** 6 (ver `request_response.json`; tokens y claves enmascarados)
