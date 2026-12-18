# TC-066 — PUT y DELETE no existen para auditoría ni interrupciones

- **Trazabilidad:** HU-012/CA3
- **Prioridad RBT:** P3
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. PUT y DELETE sobre /auditoria y sobre /interrupciones/{id}
- **Datos:** INT-0001
- **Resultado esperado:** Todas HTTP 405
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); HTTP [405, 405, 405, 405]
- **Llamadas registradas:** 5 (ver `request_response.json`; tokens y claves enmascarados)
