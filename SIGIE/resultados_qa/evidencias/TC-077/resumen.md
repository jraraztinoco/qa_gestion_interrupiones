# TC-077 — Promedio de duraciones de 60 y 180 minutos

- **Trazabilidad:** HU-010/CA3
- **Prioridad RBT:** P4
- **Estado:** PASSED
- **Duración:** 0.03 s
- **Pasos:** 1. Cerrar una de 60 min y otra de 180 min. 2. GET indicadores
- **Datos:** 60 y 180
- **Resultado esperado:** duracion_promedio_min 120 y 0 compensables
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); setup: interrupción creada en AL-02 (HTTP 201); {'activas': 0, 'clientes_afectados_activos': 0, 'compensables': 0, 'duracion_promedio_min': 120.0}
- **Llamadas registradas:** 11 (ver `request_response.json`; tokens y claves enmascarados)
