# TC-073 — Suministro sin teléfono queda SIN_TELEFONO y no frena al resto

- **Trazabilidad:** HU-009/CA5
- **Prioridad RBT:** P3
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. Crear interrupción en AL-01. 2. Revisar estados
- **Datos:** 40010010
- **Resultado esperado:** 9 REGISTRADA y 1 SIN_TELEFONO
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); 10 notificaciones, SIN_TELEFONO: ['40010010']
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
