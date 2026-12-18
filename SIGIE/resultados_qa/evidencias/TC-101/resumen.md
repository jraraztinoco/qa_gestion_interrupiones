# TC-101 — Una programada no pasa a En atención antes de su inicio

- **Trazabilidad:** HU-004/CA5; HU-007/CA4 (reprueba FIND-03)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.02 s
- **Pasos:** 1. En atención en inicio − 1 min. 2. En atención en el inicio exacto. 3. Restablecida a las T0+76 h
- **Datos:** inicio = T0+72 h
- **Resultado esperado:** Primero HTTP 409 AUN_NO_INICIA; luego 200; al restablecer duracion_min 240 y compensable=false
- **Resultado obtenido:** inicio − 1 min: HTTP 409; en el inicio exacto: HTTP 200; restablecer: HTTP 200, duracion_min=240
- **Llamadas registradas:** 5 (ver `request_response.json`; tokens y claves enmascarados)
