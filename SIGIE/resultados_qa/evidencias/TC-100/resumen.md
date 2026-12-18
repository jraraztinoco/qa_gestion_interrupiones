# TC-100 — Vencimiento del reporte: 30 min sigue duplicado y 31 min ya no

- **Trazabilidad:** HU-005/CA2 (reprueba FIND-02)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Reportar 40020001 en T0+30 min. 2. Reportar 40020001 en T0+31 min
- **Datos:** T0+30 min / T0+31 min
- **Resultado esperado:** A 30 min HTTP 200 duplicado=true; a 31 min HTTP 201 duplicado=false
- **Resultado obtenido:** a 30 min: HTTP 200, duplicado=True; a 31 min: HTTP 201, duplicado=False
- **Llamadas registradas:** 3 (ver `request_response.json`; tokens y claves enmascarados)
