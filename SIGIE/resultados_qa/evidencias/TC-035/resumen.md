# TC-035 — No se asigna en Probable ni en Cerrada

- **Trazabilidad:** HU-006/CA3
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.02 s
- **Pasos:** 1. Asignar a Probable. 2. Asignar a Cerrada
- **Datos:** CU-02
- **Resultado esperado:** 409 ESTADO_INVALIDO y 409 INTERRUPCION_CERRADA
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); 409,409
- **Llamadas registradas:** 10 (ver `request_response.json`; tokens y claves enmascarados)
