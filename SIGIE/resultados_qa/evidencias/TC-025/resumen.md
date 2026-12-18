# TC-025 — Dos cambios simultáneos: solo uno se aplica

- **Trazabilidad:** HU-007/CA7
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Enviar a la vez En atención y Cancelada
- **Datos:** AL-01, CU-01
- **Resultado esperado:** Un HTTP 200 y un HTTP 409; estado final coherente
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); HTTP [200, 409]; estado final válido
- **Llamadas registradas:** 5 (ver `request_response.json`; tokens y claves enmascarados)
