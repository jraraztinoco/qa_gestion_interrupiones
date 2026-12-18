# TC-047 — Reporte duplicado devuelve el seguimiento existente

- **Trazabilidad:** HU-001/CA2
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. Reportar dos veces 40010001
- **Datos:** 40010001
- **Resultado esperado:** Segundo HTTP 200 con duplicado true y el mismo seguimiento
- **Resultado obtenido:** 200 {'duplicado': True, 'estado': 'Abierto', 'seguimiento': 'R-000001'}
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
