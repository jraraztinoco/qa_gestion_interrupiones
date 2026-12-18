# TC-097 — UI/seguridad: el operador no puede registrar aunque fuerce la pantalla

- **Trazabilidad:** HU-011/CA5 (UI)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.69 s
- **Pasos:** 1. Ingresar operador1. 2. Mostrar por consola la sección de registro. 3. Registrar una interrupción
- **Datos:** operador1 / AL-01
- **Resultado esperado:** El servidor responde 403 SIN_PERMISO y no se crea la interrupción
- **Resultado obtenido:** panel muestra: 403 { "error": { "codigo": "SIN_PERMISO", "mensaje": "Su rol no permite esta operación" } }; no se crea ninguna interrupción
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
