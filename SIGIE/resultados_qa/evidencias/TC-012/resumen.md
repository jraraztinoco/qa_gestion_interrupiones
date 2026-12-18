# TC-012 — Reportes repetidos del mismo suministro no suman

- **Trazabilidad:** HU-005/CA3
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Reportar 3 veces 40020001. 2. Listar interrupciones
- **Datos:** mismo suministro x3
- **Resultado esperado:** Sin interrupción; 1 solo reporte registrado
- **Resultado obtenido:** HTTP [201, 200, 200]; interrupciones: 0
- **Llamadas registradas:** 4 (ver `request_response.json`; tokens y claves enmascarados)
