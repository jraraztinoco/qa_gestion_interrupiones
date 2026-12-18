# TC-105 — Un suministro con dígitos de ancho completo es rechazado con 422

- **Trazabilidad:** HU-002/CA3 (reprueba FIND-11)
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. Consultar el suministro escrito con dígitos de ancho completo
- **Datos:** ４００１０００１
- **Resultado esperado:** HTTP 422 FORMATO_INVALIDO (antes 404)
- **Resultado obtenido:** HTTP 422
- **Llamadas registradas:** 1 (ver `request_response.json`; tokens y claves enmascarados)
