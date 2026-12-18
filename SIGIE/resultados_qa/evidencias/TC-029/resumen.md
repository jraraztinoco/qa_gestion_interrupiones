# TC-029 — restablecida_en anterior al inicio o futura es rechazada

- **Trazabilidad:** HU-008/CA3
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. restablecida_en = inicio - 1 min. 2. restablecida_en = ahora + 1 h
- **Datos:** dos valores inválidos
- **Resultado esperado:** Ambas HTTP 422
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); HTTP [422, 422]
- **Llamadas registradas:** 5 (ver `request_response.json`; tokens y claves enmascarados)
