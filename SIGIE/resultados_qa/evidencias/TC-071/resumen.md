# TC-071 — Cambiar la hora estimada notifica; repetir el mismo valor no

- **Trazabilidad:** HU-009/CA3
- **Prioridad RBT:** P3
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Cambiar ETA a +5 h. 2. Repetir el mismo valor
- **Datos:** AL-03
- **Resultado esperado:** 5 notificaciones ETA_ACTUALIZADA; la repetición responde cambio false sin notificar
- **Resultado obtenido:** setup: interrupción creada en AL-03 (HTTP 201); cambio true y luego false; 5 notificaciones ETA_ACTUALIZADA
- **Llamadas registradas:** 4 (ver `request_response.json`; tokens y claves enmascarados)
