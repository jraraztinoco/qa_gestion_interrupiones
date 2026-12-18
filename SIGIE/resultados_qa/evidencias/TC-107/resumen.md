# TC-107 — UI: al vencer la sesión el panel avisa y vuelve al ingreso

- **Trazabilidad:** HU-011/CA4 (UI, reprueba FIND-11 del panel)
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.68 s
- **Pasos:** 1. Ingresar. 2. Vence el token. 3. Pulsar Actualizar lista
- **Datos:** despachador1
- **Resultado esperado:** Muestra «Su sesión venció. Ingrese nuevamente.» y solo queda el ingreso
- **Resultado obtenido:** aviso: Su sesión venció. Ingrese nuevamente.; vuelve al ingreso
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
