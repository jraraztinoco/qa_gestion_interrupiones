# TC-052 — Reporte de suministro afectado se vincula a la interrupción

- **Trazabilidad:** HU-001/CA7
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Crear interrupción. 2. Reportar 40010005
- **Datos:** AL-01
- **Resultado esperado:** Estado Vinculado
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); {'duplicado': False, 'estado': 'Vinculado', 'interrupcion_id': 'INT-0001', 'seguimiento': 'R-000001'}
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
