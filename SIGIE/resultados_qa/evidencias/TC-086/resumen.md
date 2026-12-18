# TC-086 — UI: cinco intentos fallidos bloquean la cuenta

- **Trazabilidad:** HU-011/CA3 (UI)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.99 s
- **Pasos:** 1. Cinco ingresos con clave errónea. 2. Ingresar con la clave correcta
- **Datos:** supervisor1
- **Resultado esperado:** El sexto ingreso, aun con la clave correcta, muestra 423 CUENTA_BLOQUEADA
- **Resultado obtenido:** panel muestra: 423 { "error": { "codigo": "CUENTA_BLOQUEADA", "mensaje": "Cuenta bloqueada temporalmente" } }; no se abre la sesión
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
