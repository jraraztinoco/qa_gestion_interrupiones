# TC-049 — Suministro de 8 dígitos que no existe

- **Trazabilidad:** HU-001/CA4
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. Reportar 99999999
- **Datos:** 99999999
- **Resultado esperado:** HTTP 404 SUMINISTRO_NO_ENCONTRADO
- **Resultado obtenido:** HTTP 404
- **Llamadas registradas:** 1 (ver `request_response.json`; tokens y claves enmascarados)
