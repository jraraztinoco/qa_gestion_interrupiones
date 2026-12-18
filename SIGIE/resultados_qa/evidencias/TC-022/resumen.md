# TC-022 — Cancelar exige motivo y solo desde Probable o Confirmada

- **Trazabilidad:** HU-007/CA4
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Cancelar sin motivo. 2. Con motivo desde Confirmada. 3. Cancelar desde En atención
- **Datos:** motivo: Falsa alarma
- **Resultado esperado:** 422 sin motivo; 200 con motivo; 409 desde En atención
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); setup: interrupción creada en AL-02 (HTTP 201); HTTP [422, 200, 409]
- **Llamadas registradas:** 7 (ver `request_response.json`; tokens y claves enmascarados)
