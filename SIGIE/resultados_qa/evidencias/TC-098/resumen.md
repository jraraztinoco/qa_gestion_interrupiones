# TC-098 — Un cliente puede reportar de nuevo después de Restablecida

- **Trazabilidad:** HU-001/CA4; HU-008/CA5 (reprueba FIND-01)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Reportar 40010001. 2. Asignar, En atención y Restablecida. 3. Reportar de nuevo 40010001
- **Datos:** 40010001 / 987654321
- **Resultado esperado:** El segundo reporte responde HTTP 201, duplicado=false y un seguimiento nuevo
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); HTTP 201, duplicado=False; seguimiento nuevo R-000002 (antes R-000001)
- **Llamadas registradas:** 6 (ver `request_response.json`; tokens y claves enmascarados)
