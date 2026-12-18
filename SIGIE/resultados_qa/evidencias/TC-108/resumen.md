# TC-108 — UI: el doble clic en Registrar crea una sola interrupción y muestra 201

- **Trazabilidad:** HU-003/CA1 (UI, reprueba FIND-12 del panel)
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 1.6 s
- **Pasos:** 1. Completar el formulario. 2. Doble clic en Registrar
- **Datos:** AL-01 / FALLA_EQUIPO / ahora + 2 h
- **Resultado esperado:** Una sola fila y el panel muestra HTTP 201
- **Resultado obtenido:** el panel muestra: 201 { "alimentador": "AL-01", "causa": "FALLA_EQUIPO", "clie; una sola interrupción en la lista
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
