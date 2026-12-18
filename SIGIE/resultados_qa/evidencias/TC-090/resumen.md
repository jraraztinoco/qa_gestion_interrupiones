# TC-090 — UI: hora estimada en el pasado es rechazada

- **Trazabilidad:** HU-003/CA3 (UI)
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.71 s
- **Pasos:** 1. Registrar no programada con hora estimada 1 h antes de ahora
- **Datos:** AL-01 / ahora - 1 h
- **Resultado esperado:** Muestra 422 HORA_ESTIMADA_INVALIDA y la tabla sigue vacía
- **Resultado obtenido:** panel muestra: 422 { "error": { "codigo": "HORA_ESTIMADA_INVALIDA", "mensaje": "La hora estimada debe ser futura y de máximo ; no se crea ninguna fila
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
