# TC-032 — Tras el cierre el alimentador queda libre

- **Trazabilidad:** HU-008/CA6
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Cerrar. 2. Consultar suministro. 3. Crear nueva interrupción en AL-01
- **Datos:** AL-01
- **Resultado esperado:** Suministro CON_SERVICIO y nueva interrupción HTTP 201
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); CON_SERVICIO; HTTP 201
- **Llamadas registradas:** 7 (ver `request_response.json`; tokens y claves enmascarados)
