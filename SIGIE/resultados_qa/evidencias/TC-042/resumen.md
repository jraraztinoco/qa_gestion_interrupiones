# TC-042 — Corte programado futuro se muestra como CORTE_PROGRAMADO

- **Trazabilidad:** HU-002/CA3
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Programar. 2. GET estado de 40010001
- **Datos:** AL-01
- **Resultado esperado:** CORTE_PROGRAMADO con hora estimada = fin
- **Resultado obtenido:** HTTP 201; {'estado_interrupcion': 'Confirmada', 'estado_servicio': 'CORTE_PROGRAMADO', 'hora_estimada': '2026-12-21T00:40:23-05:00', 'suministro': '40010001', 'tipo': 'PROGRAMADA'}
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
