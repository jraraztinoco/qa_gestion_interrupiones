# TC-104 — Un teléfono con dígitos no latinos es rechazado

- **Trazabilidad:** HU-001/CA3 (reprueba FIND-10)
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. Reportar con teléfono escrito en dígitos arábigo-índicos
- **Datos:** 9 seguido de 8 dígitos arábigo-índicos
- **Resultado esperado:** HTTP 422 FORMATO_INVALIDO
- **Resultado obtenido:** HTTP 422
- **Llamadas registradas:** 1 (ver `request_response.json`; tokens y claves enmascarados)
