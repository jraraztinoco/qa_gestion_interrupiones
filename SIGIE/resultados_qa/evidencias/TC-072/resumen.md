# TC-072 — Una interrupción Probable no notifica; al confirmarse sí

- **Trazabilidad:** HU-009/CA4
- **Prioridad RBT:** P3
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Crear Probable. 2. Listar. 3. Confirmar. 4. Listar
- **Datos:** AL-02 (10 suministros)
- **Resultado esperado:** 0 notificaciones en Probable y 10 al confirmar
- **Resultado obtenido:** 0 y 10
- **Llamadas registradas:** 6 (ver `request_response.json`; tokens y claves enmascarados)
