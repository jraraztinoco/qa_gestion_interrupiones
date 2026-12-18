# TC-069 — Confirmar interrupción notifica a cada suministro

- **Trazabilidad:** HU-009/CA1
- **Prioridad RBT:** P3
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Crear interrupción en AL-01. 2. Listar notificaciones
- **Datos:** AL-01 (10 suministros)
- **Resultado esperado:** 10 notificaciones CONFIRMADA, canal SMS_SIMULADO
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); 10 notificaciones
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
