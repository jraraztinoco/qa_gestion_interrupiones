# TC-070 — Cada cambio de estado notifica a todos los suministros

- **Trazabilidad:** HU-009/CA2
- **Prioridad RBT:** P3
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Crear en AL-03, asignar, En atención, Restablecida. 2. Contar
- **Datos:** AL-03 (5 suministros)
- **Resultado esperado:** 5 por cada estado: CONFIRMADA, EN_ATENCION, RESTABLECIDA (15 en total)
- **Resultado obtenido:** setup: interrupción creada en AL-03 (HTTP 201); {'CONFIRMADA': 5, 'EN_ATENCION': 5, 'RESTABLECIDA': 5}
- **Llamadas registradas:** 5 (ver `request_response.json`; tokens y claves enmascarados)
