# Verificación de los casos de regresión contra la versión anterior (ciclo 1)

Los casos de regresión de API se ejecutaron contra el sistema **sin las correcciones** (la versión del primer envío). Un caso de regresión solo es válido si falla antes de la corrección y pasa después.

| Caso | Defecto que verifica | Versión anterior (ciclo 1) | Versión corregida (ciclo 2) |
|---|---|---|---|
| TC-098 | FIND-01 | FAILED: HTTP 200, duplicado=True | PASSED |
| TC-099 | FIND-02 | FAILED: re-reporte HTTP 200, duplicado=True | PASSED |
| TC-100 | FIND-02 (límite 30/31 min) | FAILED: a 31 min HTTP 200, duplicado=True | PASSED |
| TC-101 | FIND-03 | FAILED: En atención aceptada antes del inicio (HTTP 200) | PASSED |
| TC-102 | FIND-05 | FAILED: sexto intento HTTP 401 (no bloquea al usuario inexistente) | PASSED |
| TC-103 | FIND-08 | FAILED: el token anterior seguía vigente (HTTP 200) | PASSED |
| TC-104 | FIND-10 | FAILED: HTTP 201 con dígitos no latinos | PASSED |
| TC-105 | FIND-11 | FAILED: HTTP 404 en vez de 422 | PASSED |
| TC-106 | FIND-12 | FAILED: 16.385 bytes → HTTP 422 en vez de 413 | PASSED |

Los casos de interfaz TC-107 a TC-113 verifican FIND-11 a FIND-15 del panel; el defecto original quedó evidenciado en las hipótesis HYP-14 a HYP-18 del ciclo 1 (`resultados_qa/ciclo1/exploratorio_ciclo1/`).
