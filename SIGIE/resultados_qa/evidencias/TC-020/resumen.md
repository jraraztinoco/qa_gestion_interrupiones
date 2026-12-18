# TC-020 — En atención sin cuadrilla es rechazado

- **Trazabilidad:** HU-007/CA2
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. PATCH En atención
- **Datos:** AL-01
- **Resultado esperado:** HTTP 409 SIN_CUADRILLA
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); HTTP 409 {'error': {'codigo': 'SIN_CUADRILLA', 'mensaje': 'Asigne una cuadrilla antes de pasar a En atención'}}
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
