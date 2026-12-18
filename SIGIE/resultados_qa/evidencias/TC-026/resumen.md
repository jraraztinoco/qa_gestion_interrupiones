# TC-026 — Restablecer con inicio 2 h atrás da 120 min y no compensable

- **Trazabilidad:** HU-008/CA1
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Restablecer sin restablecida_en
- **Datos:** inicio = ahora-2 h
- **Resultado esperado:** duracion_min 120, compensable false
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); 120 min, compensable=False
- **Llamadas registradas:** 4 (ver `request_response.json`; tokens y claves enmascarados)
