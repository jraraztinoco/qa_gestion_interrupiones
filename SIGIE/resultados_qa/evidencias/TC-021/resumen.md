# TC-021 — Saltos y retrocesos de estado son rechazados

- **Trazabilidad:** HU-007/CA3
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.02 s
- **Pasos:** 1. Confirmada→Restablecida. 2. Probable→En atención. 3. En atención→Confirmada
- **Datos:** transiciones inválidas
- **Resultado esperado:** Todas HTTP 409 TRANSICION_INVALIDA
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); códigos ['TRANSICION_INVALIDA', 'TRANSICION_INVALIDA', 'TRANSICION_INVALIDA']
- **Llamadas registradas:** 9 (ver `request_response.json`; tokens y claves enmascarados)
