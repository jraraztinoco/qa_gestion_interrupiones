# TC-085 — UI: clave incorrecta no inicia sesión y muestra el error

- **Trazabilidad:** HU-011/CA2 (UI)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.57 s
- **Pasos:** 1. Ingresar despachador1 con clave errónea
- **Datos:** despachador1 / Clave#Mala1
- **Resultado esperado:** Muestra 401 CREDENCIALES_INVALIDAS y sigue en la pantalla de ingreso
- **Resultado obtenido:** panel muestra: 401 { "error": { "codigo": "CREDENCIALES_INVALIDAS", "mensaje": "Usuario o clave incorrectos" } }; permanece en el ingreso
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
