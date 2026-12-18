# TC-088 — UI: el supervisor ve todo y cerrar sesión devuelve al ingreso

- **Trazabilidad:** HU-011/CA6 (UI)
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.65 s
- **Pasos:** 1. Ingresar supervisor1. 2. Revisar secciones. 3. Cerrar sesión
- **Datos:** supervisor1
- **Resultado esperado:** Ve las 5 secciones de trabajo; al salir, solo queda el ingreso y la tabla se vacía
- **Resultado obtenido:** ve todas las secciones; tras salir solo ve el ingreso; la tabla queda vacía
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
