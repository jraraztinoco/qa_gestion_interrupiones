# TC-089 — UI: el despachador registra una interrupción no programada

- **Trazabilidad:** HU-003/CA1 (UI)
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.71 s
- **Pasos:** 1. Elegir NO_PROGRAMADA, AL-01, FALLA_EQUIPO, hora estimada en 2 h. 2. Registrar
- **Datos:** AL-01 / FALLA_EQUIPO / ahora + 2 h
- **Resultado esperado:** Muestra HTTP 201 y la tabla lista INT-0001 en estado Confirmada
- **Resultado obtenido:** panel muestra: 201 { "alimentador": "AL-01", "causa": "FALLA_EQUIPO", "clientes_afectados": 10, "compensable": null, "cuadril; fila: INT-0001 NO_PROGRAMADA AL-01 Confirmada - 10 - No
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
