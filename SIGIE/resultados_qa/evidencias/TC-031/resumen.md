# TC-031 — Cerrar deja la interrupción inmodificable y resuelve los reportes

- **Trazabilidad:** HU-008/CA5
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.02 s
- **Pasos:** 1. Reportar 2 suministros. 2. Restablecer y cerrar. 3. Intentar editar
- **Datos:** AL-01
- **Resultado esperado:** Reportes Resuelto; cambio posterior HTTP 409 INTERRUPCION_CERRADA
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); estado Cerrada; los reportes previos ya no bloquean un reporte nuevo (están Resueltos); no admite cambios
- **Llamadas registradas:** 10 (ver `request_response.json`; tokens y claves enmascarados)
