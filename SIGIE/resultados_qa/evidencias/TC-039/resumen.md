# TC-039 — La cuadrilla se libera al restablecer y al cancelar

- **Trazabilidad:** HU-006/CA7
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.02 s
- **Pasos:** 1. Restablecer la primera. 2. Cancelar la segunda (con CU-02). 3. Ver cuadrillas
- **Datos:** CU-01, CU-02
- **Resultado esperado:** Ambas cuadrillas Disponible
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); setup: interrupción creada en AL-02 (HTTP 201); {'CU-01': 'Disponible', 'CU-02': 'Disponible', 'CU-03': 'Disponible'}
- **Llamadas registradas:** 8 (ver `request_response.json`; tokens y claves enmascarados)
