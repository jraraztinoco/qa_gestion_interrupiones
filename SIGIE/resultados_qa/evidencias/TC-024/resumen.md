# TC-024 — Interrupción Cerrada o Cancelada no admite cambios

- **Trazabilidad:** HU-007/CA6
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.02 s
- **Pasos:** 1. Cerrar una. 2. Cancelar otra. 3. Intentar cambiar cada una
- **Datos:** AL-01, AL-02
- **Resultado esperado:** Ambas HTTP 409 INTERRUPCION_CERRADA
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); setup: interrupción creada en AL-02 (HTTP 201); 409,409
- **Llamadas registradas:** 9 (ver `request_response.json`; tokens y claves enmascarados)
