# TC-014 — Cinco reportes simultáneos crean una sola interrupción

- **Trazabilidad:** HU-005/CA5
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Enviar 5 reportes simultáneos de suministros distintos. 2. Listar interrupciones
- **Datos:** 40020001 a 40020005 en paralelo
- **Resultado esperado:** Exactamente 1 interrupción activa y 5 reportes vinculados o abiertos sin duplicar
- **Resultado obtenido:** HTTP [201, 201, 201, 201, 201]; interrupciones activas en AL-02: 1
- **Llamadas registradas:** 6 (ver `request_response.json`; tokens y claves enmascarados)
