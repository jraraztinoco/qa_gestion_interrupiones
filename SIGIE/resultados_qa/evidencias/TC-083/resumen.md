# TC-083 — UI: el portal informa error ante un suministro inválido

- **Trazabilidad:** HU-001/CA3
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.55 s
- **Pasos:** 1. Escribir 1234 como suministro. 2. Consultar
- **Datos:** 1234
- **Resultado esperado:** El portal muestra el error 422 FORMATO_INVALIDO
- **Resultado obtenido:** portal muestra: 422 { "error": { "codigo": "FORMATO_INVALIDO", "mensaje": "El suministro debe tener 8 dígitos numéricos" } }
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
