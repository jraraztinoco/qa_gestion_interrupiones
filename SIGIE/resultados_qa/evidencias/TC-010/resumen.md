# TC-010 — Dos reportes no crean interrupción

- **Trazabilidad:** HU-005/CA1
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Reportar 40020001. 2. Reportar 40020002. 3. Listar interrupciones
- **Datos:** 2 suministros distintos de AL-02
- **Resultado esperado:** Ambos reportes Abierto; 0 interrupciones
- **Resultado obtenido:** ambos Abierto; interrupciones creadas: 0
- **Llamadas registradas:** 3 (ver `request_response.json`; tokens y claves enmascarados)
