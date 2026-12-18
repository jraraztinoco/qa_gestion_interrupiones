# TC-065 — El reporte de un cliente se audita como 'publico'

- **Trazabilidad:** HU-012/CA2
- **Prioridad RBT:** P3
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. Reportar. 2. Ver auditoría
- **Datos:** 40010001
- **Resultado esperado:** Registro CREAR_REPORTE con usuario publico
- **Resultado obtenido:** [{'accion': 'CREAR_REPORTE', 'antes': None, 'despues': {'suministro': '40010001'}, 'entidad_id': 'R-000001', 'fecha': '2026-12-17T20:40:31-05:00', 'id': 1, 'usuario': 'publico'}]
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
