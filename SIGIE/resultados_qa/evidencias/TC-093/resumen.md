# TC-093 — UI: pasar a En atención sin cuadrilla es rechazado

- **Trazabilidad:** HU-007/CA3 (UI)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.84 s
- **Pasos:** 1. Registrar. 2. Cambiar a En atención sin asignar cuadrilla
- **Datos:** INT-0001
- **Resultado esperado:** Muestra 409 SIN_CUADRILLA y la fila sigue en Confirmada
- **Resultado obtenido:** panel muestra: 409 { "error": { "codigo": "SIN_CUADRILLA", "mensaje": "Asigne una cuadrilla antes de pasar a En atención" } }; la fila sigue Confirmada
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
