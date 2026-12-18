# TC-075 — Indicadores con dos interrupciones activas

- **Trazabilidad:** HU-010/CA1
- **Prioridad RBT:** P4
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Crear ambas. 2. GET indicadores
- **Datos:** 15 suministros
- **Resultado esperado:** activas 2, clientes_afectados_activos 15
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); setup: interrupción creada en AL-03 (HTTP 201); {'activas': 2, 'clientes_afectados_activos': 15, 'compensables': 0, 'duracion_promedio_min': None}
- **Llamadas registradas:** 3 (ver `request_response.json`; tokens y claves enmascarados)
