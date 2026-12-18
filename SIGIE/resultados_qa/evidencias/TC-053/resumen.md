# TC-053 — Registrar interrupción no programada

- **Trazabilidad:** HU-003/CA1
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. POST /api/interrupciones
- **Datos:** AL-01, FALLA_EQUIPO, +3 h
- **Resultado esperado:** HTTP 201, estado Confirmada, 10 clientes afectados
- **Resultado obtenido:** 201 Confirmada
- **Llamadas registradas:** 1 (ver `request_response.json`; tokens y claves enmascarados)
