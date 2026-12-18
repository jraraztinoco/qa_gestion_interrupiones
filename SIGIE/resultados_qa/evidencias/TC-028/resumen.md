# TC-028 — Duración de 241 minutos es compensable

- **Trazabilidad:** HU-008/CA2
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Restablecer con restablecida_en = inicio + 241 min
- **Datos:** 241 min
- **Resultado esperado:** duracion_min 241, compensable true
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); 241 min, compensable=True
- **Llamadas registradas:** 4 (ver `request_response.json`; tokens y claves enmascarados)
