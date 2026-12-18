# TC-013 — Con interrupción activa el reporte se vincula a ella

- **Trazabilidad:** HU-005/CA4
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Crear interrupción en AL-01. 2. Reportar 40010001
- **Datos:** AL-01
- **Resultado esperado:** Reporte Vinculado a la interrupción existente; sin nuevas interrupciones
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); {'duplicado': False, 'estado': 'Vinculado', 'interrupcion_id': 'INT-0001', 'seguimiento': 'R-000001'}; una sola interrupción
- **Llamadas registradas:** 3 (ver `request_response.json`; tokens y claves enmascarados)
