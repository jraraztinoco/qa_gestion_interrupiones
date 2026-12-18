# TC-099 — Un reporte sin agrupar vence y no bloquea ni impide agrupar

- **Trazabilidad:** HU-005/CA2 (reprueba FIND-02)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Reportar 40020001 en T0. 2. 24 h después reportar 40020002 y 40020003. 3. Reportar de nuevo 40020001
- **Datos:** 40020001, 40020002, 40020003
- **Resultado esperado:** El re-reporte responde 201 (no duplicado) y se crea 1 interrupción Probable
- **Resultado obtenido:** re-reporte HTTP 201, duplicado=False; interrupciones creadas: 1
- **Llamadas registradas:** 5 (ver `request_response.json`; tokens y claves enmascarados)
