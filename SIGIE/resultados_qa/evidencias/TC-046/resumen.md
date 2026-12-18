# TC-046 — Reporte válido genera seguimiento

- **Trazabilidad:** HU-001/CA1
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. POST /api/reportes
- **Datos:** 40010001 / 987654321
- **Resultado esperado:** HTTP 201, seguimiento R-nnnnnn, estado Abierto
- **Resultado obtenido:** 201 {'duplicado': False, 'estado': 'Abierto', 'interrupcion_id': None, 'seguimiento': 'R-000001'}
- **Llamadas registradas:** 1 (ver `request_response.json`; tokens y claves enmascarados)
