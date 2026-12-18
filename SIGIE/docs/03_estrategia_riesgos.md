# Estrategia de pruebas basada en riesgos — SIGIE

**Skill aplicada:** `estrategia-risk-based-testing` · Modelo R = I × P (1–25). Niveles: Crítico P1 (16–25), Alto P2 (10–15), Medio P3 (5–9), Bajo P4 (1–4).

## 1. Contexto y restricciones

- **Sistema / Release:** SIGIE v1.0 (sistema de gestión de interrupciones eléctricas de LuzAndina Distribución).
- **Restricción operativa:** entrega el mismo día. Se asume una ventana de 9,5 horas de QA `[SUPUESTO]` (8 h iniciales, ampliadas a 9,5 h al incorporar el panel interno y el charter 04), que incluye 2,0 h de pruebas exploratorias. Las horas son de planificación para ejecución manual; la ejecución real fue automatizada y asistida por IA.
- **Base de la probabilidad:** todo el código es nuevo (sin historial de defectos). P refleja complejidad y concurrencia; hay que recalcularla tras el primer ciclo de defectos.

## 2. Matriz de priorización RBT

| Orden | Módulo | I | P | R = I×P | Nivel / Prioridad | Casos | Horas | Estrategia QA | Justificación de I | Justificación de P |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | HU-005 Agrupar reportes | 4 | 5 | 20 | Crítico (P1) | 10 | 1,0 | Exhaustiva + BVA + concurrencia | Una interrupción no detectada o duplicada retrasa la atención de todos los clientes del alimentador y envía cuadrillas dobles. | Lógica nueva con ventana de tiempo, umbral y carreras entre reportes simultáneos. |
| 2 | HU-011 Inicio de sesión y roles | 5 | 4 | 20 | Crítico (P1) | 11 | 1,0 | Exhaustiva + seguridad + BVA | Acceso indebido permite cerrar o cancelar interrupciones y ver auditoría. | Autenticación propia con tokens, bloqueo y matriz de permisos nuevos. |
| 3 | HU-007 Estados de la interrupción | 4 | 4 | 16 | Crítico (P1) | 8 | 0,75 | Transición de estados + concurrencia | Un estado incorrecto engaña al cliente y a la operación. | Máquina de estados con condiciones (cuadrilla, motivo) y cambios simultáneos. |
| 4 | HU-006 Asignar cuadrilla | 4 | 4 | 16 | Crítico (P1) | 7 | 0,75 | Negativas + concurrencia | Una cuadrilla doble-asignada deja una zona sin atender. | Recurso compartido con asignaciones simultáneas. |
| 5 | HU-008 Restablecer, cerrar y medir | 4 | 3 | 12 | Alto (P2) | 7 | 0,5 | BVA del umbral + flujo E2E | Una duración mal medida produce compensaciones erróneas. | Cálculo con fechas y un umbral exacto. |
| 6 | HU-001 Reportar falta de luz | 4 | 3 | 12 | Alto (P2) | 9 | 0,5 | EP + BVA de formatos + duplicados | Es el punto de entrada de toda la operación. | Muchas validaciones de formato y regla de duplicado. |
| 7 | HU-003 Registrar interrupción | 4 | 3 | 12 | Alto (P2) | 6 | 0,25 | BVA de fechas + negativas | Origen del evento que se comunica a todos los clientes. | Reglas de hora estimada e inicio con rangos. |
| 8 | Interfaz web: portal del cliente y panel interno | 4 | 3 | 12 | Alto (P2) | 27 | 1,0 | E2E por rol + permisos + errores en pantalla | Si el panel falla, el personal no puede operar el sistema y no hay forma de ver los permisos por rol. | Código nuevo de interfaz con sesión, estados en pantalla y llamadas asíncronas. |
| 9 | HU-002 Consulta pública | 5 | 2 | 10 | Alto (P2) | 7 | 0,5 | Seguridad (PII) + EP | Exponer datos personales del titular es una brecha. | Lectura simple, pocos campos. |
| 10 | HU-004 Programar interrupción | 3 | 3 | 9 | Medio (P3) | 6 | 0,25 | BVA de anticipación y duración | Un corte mal programado tiene alternativa operativa (reprogramar). | Reglas de fechas con cruce de programaciones. |
| 11 | HU-009 Notificaciones | 3 | 3 | 9 | Medio (P3) | 6 | 0,25 | Flujo E2E + conteos | Falla la comunicación pero existe la consulta pública. | Fan-out por suministro con casos sin teléfono. |
| 12 | HU-012 Auditoría | 4 | 2 | 8 | Medio (P3) | 5 | 0,25 | Positiva + seguridad | La trazabilidad es un objetivo de negocio, pero no frena la operación. | Registro simple, sin lógica compleja. |
| 13 | RNF-001 Rendimiento de la consulta | 3 | 2 | 6 | Medio (P3) | 1 | 0,25 | Carga de 50 consultas | Una consulta lenta no impide restablecer el servicio. | Consulta de lectura en memoria. |
| 14 | HU-010 Indicadores (+ RNF-004 errores) | 2 | 2 | 4 | Bajo (P4) | 5 | 0,25 | Smoke | Informativo; no afecta la operación. | Cálculos de agregación simples. |
| — | Pruebas exploratorias (4 charters de 30 min) | | | | P1/P2 | 18 hipótesis | 2,0 | SBTM | Descubrir lo que los casos formales no prevén | |
| | **Total** | | | | | 116 casos + 18 hipótesis | **9.5** | | | |

Verificación aritmética: P1 = 3,5 h; P2 = 2,75 h; P3 = 1,0 h; P4 = 0,25 h; exploratorio = 2,0 h; suma = 9,5 h.

## 3. Distribución del esfuerzo y riesgo residual

- **Cobertura P1 + P2:** 6.25 h de 9,5 h = 65.8% del esfuerzo total (objetivo 65–80 %). Si se suman las exploratorias, que apuntan a riesgos P1/P2, llega a 86.8%.
- **Casos por prioridad (ejecutados):** P1 = 48, P2 = 38, P3 = 24, P4 = 6.
- **Riesgo residual asumido:** HU-010 (indicadores) solo con prueba de humo; sin pruebas de navegadores distintos de Chromium (el panel se probó en escritorio y en 375 px); sin pruebas de carga sostenida (solo 50 consultas simultáneas); notificaciones sin canal real (SMS simulado); datos solo en memoria (sin pruebas de persistencia ni respaldo).

## 4. Criterios de salida (Go / No-Go)

- **GO:** 0 defectos críticos o bloqueantes abiertos en P1 y 100 % de los casos P1 ejecutados y aprobados.
- **NO-GO:** cualquier defecto abierto en una historia P1, o tasa de fallo mayor a 10 % en P2.

## 5. Mensaje ejecutivo para aprobación

> Probaremos primero y con mayor profundidad lo que más daño causa si falla: agrupación de reportes, autenticación y roles, estados de la interrupción y asignación de cuadrillas (66 % del esfuerzo va a riesgos P1 y P2, panel interno incluido). Los indicadores y los mensajes de error quedan con una prueba de humo. No se cubren pruebas de carga sostenida, navegadores adicionales ni un canal real de notificación; ese riesgo residual se acepta para esta versión. La salida a producción requiere cero defectos abiertos en las historias P1.

## 6. Reevaluación tras el ciclo 1 (probabilidad con historial de defectos)

Con los defectos hallados, la **probabilidad (P)** deja de ser una estimación y pasa a tener historial real (escala: «historial frecuente de bugs» = 4 o 5). El impacto (I) no cambia.

| Módulo | I | P antes | P después | R antes → después | Nivel después | Hallazgos que justifican el cambio |
|---|---|---|---|---|---|---|
| HU-001 Reportar falta de luz | 4 | 3 | 4 | 12 → 16 | Crítico (P1) | FIND-01, FIND-10 |
| HU-008 Restablecer, cerrar y medir | 4 | 3 | 4 | 12 → 16 | Crítico (P1) | FIND-01, FIND-03 |
| Panel interno web | 4 | 3 | 4 | 12 → 16 | Crítico (P1) | FIND-11, FIND-12 |
| HU-004 Programar interrupción | 3 | 3 | 4 | 9 → 12 | Alto (P2) | FIND-03 |
| HU-002 Consulta pública | 5 | 2 | 3 | 10 → 15 | Alto (P2) | FIND-11 |
| HU-005 Agrupar reportes | 4 | 5 | 5 | 20 → 20 | Crítico (P1) | FIND-02 (ya estaba en P=5) |
| HU-011 Inicio de sesión y roles | 5 | 4 | 4 | 20 → 20 | Crítico (P1) | FIND-05, FIND-08 (corregidos; P se mantiene hasta repetir) |

**Esfuerzo planificado del ciclo 2 (3,0 h):** regresión P1 = 1,5 h; regresión P2 = 0,5 h; regresión P3 = 0,5 h; repetición de las 18 hipótesis exploratorias = 0,5 h. Cobertura P1 + P2 = 2,0 / 3,0 = 66,7 %. La ejecución real fue automatizada y tardó segundos.

**Regla de prioridad de los casos del ciclo 2:** el caso hereda el nivel del módulo y se ajusta por la severidad del defecto que verifica (los defectos de uso del panel, de severidad Baja, quedan en P3).

**Criterios de salida del ciclo 2:** GO si todos los casos P1 pasan y no hay defectos de severidad Alta abiertos; los hallazgos Medios abiertos solo se aceptan con decisión escrita del Product Owner (D-28).
