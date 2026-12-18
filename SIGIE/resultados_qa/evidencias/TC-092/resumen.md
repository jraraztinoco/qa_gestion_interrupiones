# TC-092 — UI: ciclo completo de una interrupción desde el panel

- **Trazabilidad:** HU-006/007/008 (UI)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 1.09 s
- **Pasos:** 1. Registrar. 2. Asignar CU-01. 3. En atención. 4. Restablecida. 5. Cerrada
- **Datos:** AL-01 / CU-01
- **Resultado esperado:** La fila pasa por Confirmada, En atención, Restablecida y Cerrada con cuadrilla CU-01 y duración numérica
- **Resultado obtenido:** asignar: 200 { "alimentador": "AL-01", "causa": "FALLA_EQUIPO", "clientes_afectados": 10, "compensable": null, "cuadril; En atención: 200 { "alimentador": "AL-01", "causa": "FALLA_EQUIPO", "clientes_afectados": 10, "compensable": null, "cuadril; Restablecida: 200 { "alimentador": "AL-01", "causa": "FALLA_EQUIPO", "clientes_afectados": 10, "compensable": false, "cuadri; Cerrada: 200 { "alimentador": "AL-01", "causa": "FALLA_EQUIPO", "clientes_afectados": 10, "compensable": false, "cuadri; fila final: INT-0001 NO_PROGRAMADA AL-01 Cerrada CU-01 10 0 No; muestra la duración medida
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
