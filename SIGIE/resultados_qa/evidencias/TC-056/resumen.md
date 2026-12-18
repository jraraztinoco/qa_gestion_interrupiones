# TC-056 — No se crea otra interrupción activa en el mismo alimentador

- **Trazabilidad:** HU-003/CA4
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.02 s
- **Pasos:** 1. Crear otra en AL-01. 2. Crear manual en AL-02 con Probable
- **Datos:** AL-01, AL-02
- **Resultado esperado:** Ambas HTTP 409 INTERRUPCION_ACTIVA_EXISTENTE
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); 409,409
- **Llamadas registradas:** 6 (ver `request_response.json`; tokens y claves enmascarados)
