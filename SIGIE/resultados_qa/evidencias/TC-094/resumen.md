# TC-094 — UI: cancelar exige motivo

- **Trazabilidad:** HU-007/CA5 (UI)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.88 s
- **Pasos:** 1. Cancelar sin motivo. 2. Cancelar con motivo 'Falsa alarma confirmada'
- **Datos:** INT-0001
- **Resultado esperado:** Primero 422 MOTIVO_OBLIGATORIO; luego 200 y la fila queda Cancelada
- **Resultado obtenido:** sin motivo: 422 { "error": { "codigo": "MOTIVO_OBLIGATORIO", "mensaje": "La cancelación exige motivo" } }; con motivo: 200 { "alimentador": "AL-01", "causa": "FALLA_EQUIPO", "clientes_afectados": 10, "compensable": null, "cuadril; la fila queda Cancelada
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
