# TC-027 — Duración de 240 minutos no es compensable

- **Trazabilidad:** HU-008/CA2
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Restablecer con restablecida_en = inicio + 240 min
- **Datos:** 240 min
- **Resultado esperado:** duracion_min 240, compensable false
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); 240 min, compensable=False
- **Llamadas registradas:** 4 (ver `request_response.json`; tokens y claves enmascarados)
