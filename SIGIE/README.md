# SIGIE · Sistema de Gestión de Interrupciones Eléctricas

Caso de negocio ficticio: **LuzAndina Distribución S.A.** Proyecto final de la Especialización en QA & Testing Engineering con IA.

SIGIE es una versión simple, creada con IA, para poder ejecutar las pruebas del proyecto. Es una API REST en Flask con dos pantallas web:

- **Entrada por defecto** (`/`): formulario de usuario y clave. Dentro, **todos los perfiles** pueden reportar un corte y consultar un suministro, y cada rol ve además sus opciones de gestión.
- **Portal público** (`/portal`): consulta y reporte sin usuario, para clientes que no tienen sesión.

Los datos viven en memoria y son sintéticos: al cerrar el sistema se borran y al volver a abrirlo se vuelven a cargar.

---

## 1. Cómo levantar el sistema

### Requisitos
- Python 3.10 o superior (en Windows, con la opción "Add python.exe to PATH" o con el Python install manager).
- Paquete `flask`. Para correr las pruebas automatizadas también `requests` y `playwright`.

### Opción rápida (Windows)
Haz doble clic en `iniciar_sigie.bat`. Instala Flask si falta, levanta el sistema y abre el navegador en el portal.

### Opción manual (PowerShell)
```powershell
py -m pip install flask
cd src
$env:PORT="5055"
py app.py
```
En Linux o Mac: `pip install flask && cd src && PORT=5055 python3 app.py`.

Deja la ventana abierta mientras uses el sistema. Con `Ctrl+C` se detiene.

### Direcciones
| Qué | URL |
|---|---|
| Entrada con inicio de sesión (por defecto) | http://127.0.0.1:5055/ |
| Portal público sin usuario | http://127.0.0.1:5055/portal |

### Variables de entorno
| Variable | Efecto |
|---|---|
| `PORT` | Puerto (por defecto 5055). |
| `SIGIE_SEED=0` | Arranca sin datos de demostración (sistema vacío, solo catálogo base). |
| `SIGIE_ENV=test` | Modo de pruebas: sistema limpio, reloj controlado con la cabecera `X-Test-Now` y ganchos `/api/_test/*`. **Solo para correr las pruebas automatizadas.** |

---

## 2. Datos de demostración

Al arrancar normalmente el sistema carga estos datos, calculados respecto a la hora actual, para que todas las opciones tengan algo que mostrar.

### Usuarios del panel
| Usuario | Clave | Rol | Qué puede hacer |
|---|---|---|---|
| `operador1` | `Demo#2026` | operador | Ver la lista de interrupciones y las cuadrillas |
| `despachador1` | `Demo#2026` | despachador | Lo del operador, más registrar, gestionar y ver notificaciones |
| `supervisor1` | `Demo#2026` | supervisor | Lo del despachador, más indicadores y auditoría |

Son credenciales sintéticas, solo de prueba. Tras 5 intentos fallidos la cuenta se bloquea 15 minutos; reiniciar el sistema la libera.

### Suministros (clientes)
| Alimentador | Suministros | Situación al arrancar |
|---|---|---|
| AL-01 | 40010001 a 40010010 (10) | Interrupción **En atención** con la cuadrilla CU-01 |
| AL-02 | 40020001 a 40020010 (10) | Interrupción **Confirmada**, aún sin cuadrilla |
| AL-03 | 40030001 a 40030005 (5) | **Corte programado** en 3 días (mantenimiento de 4 h) |
| AL-04 | 40040001 a 40040003 (3) | Interrupción **Probable**, creada por 3 reportes de clientes distintos |
| AL-05 | 40050001 a 40050004 (4) | Sin interrupciones: **CON_SERVICIO** |

El suministro `40010010` no tiene teléfono registrado: sus notificaciones salen como `SIN_TELEFONO`.

### Interrupciones cargadas
| ID | Alim. | Tipo | Estado | Para qué sirve |
|---|---|---|---|---|
| INT-0001 | AL-03 | No programada | Cerrada, 300 min | Caso **compensable** (más de 240 min) |
| INT-0002 | AL-01 | No programada | Cerrada, 90 min | Cierre normal, no compensable |
| INT-0003 | AL-04 | No programada | Cancelada | Cancelación con motivo |
| INT-0004 | AL-02 | Programada | Cerrada, 240 min | Valor límite: 240 min exactos **no** compensa |
| INT-0005 | AL-04 | No programada | Restablecida, 150 min | Lista para pasar a **Cerrada** |
| INT-0006 | AL-01 | No programada | En atención | Cuadrilla CU-01 asignada; 4 reportes vinculados |
| INT-0007 | AL-02 | No programada | Confirmada | Sirve para **asignar cuadrilla** y pasar a En atención |
| INT-0008 | AL-03 | Programada | Confirmada | Empieza en 3 días; todavía no afecta el servicio |
| INT-0009 | AL-04 | No programada | Probable | Sirve para **confirmar** o **cancelar** |

Cuadrillas: `CU-01` Asignada; `CU-02` y `CU-03` Disponibles. También hay notificaciones simuladas y registros de auditoría para todas las interrupciones.

---

## 3. Cómo se usa

### 3.1 Portal público (`/portal`) · no pide usuario
**Consultar el estado del suministro**
1. Escribe el número de 8 dígitos y pulsa **Consultar**.
2. Resultado según el suministro:

| Suministro | Resultado |
|---|---|
| `40050001` | `CON_SERVICIO` |
| `40010001` | `SIN_SERVICIO` y hora estimada de restablecimiento |
| `40030001` | `CORTE_PROGRAMADO` con fecha de inicio |
| `40040001` | `SIN_SERVICIO`, estado Probable, sin hora estimada |
| `12345678` | Error: suministro no encontrado |
| `1234` | Error: debe tener 8 dígitos |

**Reportar una falta de luz**
1. Escribe el suministro (8 dígitos), el teléfono (9 dígitos, empieza con 9) y, si quieres, una descripción (máximo 200 caracteres).
2. Pulsa **Reportar**. El sistema devuelve un número de seguimiento `R-000xxx`.
3. Si el suministro ya tiene un reporte abierto o la zona ya tiene una interrupción activa, el reporte se vincula a ella.
4. **Para ver la agrupación automática:** reporta tres suministros distintos de AL-05 (`40050001`, `40050002`, `40050003`, con teléfonos como `987654321`). Al tercer reporte, en menos de 30 minutos, se crea una interrupción **Probable** y la consulta de esos suministros pasa a `SIN_SERVICIO`.

### 3.2 Entrada con sesión (`/`)
1. Al abrir la dirección solo aparece el formulario de usuario y clave. Ingresa con un usuario de la tabla (para ver todo, `supervisor1`). La sesión dura 60 minutos y se conserva al recargar la página.
2. Las secciones disponibles según el rol:

| Sección | Qué hacer |
|---|---|
| **Reportar un corte o consultar un suministro** (todos los perfiles) | Consultar el estado de un suministro o reportar una falta de luz con suministro, teléfono y descripción opcional. El reporte queda auditado a nombre del usuario. |
| **Interrupciones** | Ver la lista, filtrar por estado o alimentador y hacer clic en una fila para ver el detalle con sus reportes. |
| **Cuadrillas** | Pulsar **Ver cuadrillas** para ver cuáles están disponibles o asignadas. |
| **Registrar interrupción** (despachador y supervisor) | Elegir tipo. *No programada*: alimentador, causa y hora estimada (futura, máximo 24 h). *Programada*: alimentador, inicio y fin (al menos 48 h de anticipación, máximo 12 h de duración, sin cruzarse con otra del mismo alimentador). |
| **Gestionar interrupción** (despachador y supervisor) | Escribir el ID (por ejemplo `INT-0007`), **asignar cuadrilla**, **cambiar estado** o **cambiar la hora estimada**. |
| **Notificaciones** (despachador y supervisor) | Ver los avisos simulados, filtrando por suministro o interrupción. |
| **Supervisión** (solo supervisor) | **Indicadores** (activas, clientes afectados, duración promedio, compensables) y **Auditoría** (quién hizo qué y cuándo). |

### 3.3 Flujo de estados
`Probable → Confirmada → En atención → Restablecida → Cerrada`. También se puede pasar a `Cancelada` desde Probable o Confirmada, y la cancelación exige un motivo.

Reglas que conviene conocer:
- Para pasar a **En atención** hay que asignar antes una cuadrilla disponible.
- Una interrupción programada no pasa a En atención antes de su hora de inicio.
- Al **Restablecer** se calcula la duración y se marca como compensable si supera 240 minutos.
- Solo puede haber una interrupción activa por alimentador.

### 3.4 Recorrido sugerido para probar todo (con los datos cargados)
1. Entra como `despachador1`. En **Gestionar**, escribe `INT-0007`, asigna `CU-02` y cambia el estado a **En atención**.
2. Cambia `INT-0007` a **Restablecida** y luego a **Cerrada**. Consulta `40020001` en la sección de reporte (o en `/portal`): vuelve a `CON_SERVICIO`.
3. En `INT-0009` (Probable) cambia el estado a **Confirmada**. Revisa **Notificaciones**.
4. Pasa `INT-0005` (Restablecida) a **Cerrada**.
5. Registra una interrupción no programada en `AL-05` con hora estimada futura (por ejemplo, dentro de 5 horas) y verifica el cambio consultando `40050001`. Cada alimentador admite una sola interrupción activa; si antes probaste la agrupación de reportes en AL-05, se creó una Probable y el registro dará conflicto: reinicia el sistema o usa otro alimentador cuya interrupción hayas cerrado (por ejemplo AL-02).
6. Entra como `supervisor1`: revisa **Indicadores** y **Auditoría**, que registra los cambios anteriores.
7. Entra como `operador1`: comprueba que solo ve la lista y las cuadrillas.

### 3.5 API (referencia rápida)
Las rutas están en `src/app.py`. Las protegidas usan `Authorization: Bearer <token>`.

| Método y ruta | Rol |
|---|---|
| `POST /api/auth/login` | Público |
| `POST /api/reportes` | Público (con sesión queda auditado a nombre del usuario) |
| `GET /api/suministros/<n>/estado` | Público |
| `GET /api/interrupciones`, `GET /api/interrupciones/<id>`, `GET /api/cuadrillas` | operador, despachador, supervisor |
| `POST /api/interrupciones`, `POST .../cuadrilla`, `PATCH .../estado`, `PATCH .../hora-estimada` | despachador, supervisor |
| `GET /api/notificaciones` | despachador, supervisor |
| `GET /api/indicadores`, `GET /api/auditoria` | supervisor |

---

## 4. Pruebas automatizadas

Las pruebas parten de un sistema limpio, por eso se levantan en modo de pruebas y en otra ventana (puerto 5055):

```powershell
# Ventana 1
py -m pip install flask requests playwright
py -m playwright install chromium
cd src
$env:SIGIE_ENV="test"; $env:PORT="5055"
py app.py

# Ventana 2
cd qa
py run.py            # 116 casos formales, evidencias en resultados_qa/evidencias/TC-XXX/
py exploratorio.py   # 18 hipótesis exploratorias
py generar_docs.py   # regenera documentos y el reporte de ejecución
```

Si el sistema está en modo normal (con datos de demostración), las pruebas fallan porque esperan un sistema vacío.

## 5. Estructura del repositorio
| Carpeta | Contenido |
|---|---|
| `src/` | Sistema (`app.py`) y pantallas web (`static/index.html`, `static/panel.html`) |
| `qa/` | Arnés y casos automatizados (`framework.py`, `casos.py`, `run.py`, `exploratorio.py`, `generar_docs.py`) |
| `docs/` | Auditoría de HU, casos de prueba, estrategia de riesgos, escenarios exploratorios |
| `entregables/` | Los 5 entregables: presentación, requerimientos, HU base, HU refinadas, reporte de ejecución |
| `resultados_qa/` | Evidencias por caso, resultados, ciclo 1 y ciclo 2, y los libros Excel consolidados (`Evidencias_Casos_SIGIE.xlsx`, `Evidencias_Exploratorios_SIGIE.xlsx`; se regeneran con `qa/generar_excel.py`) |
| `ppt/` | Generador de la presentación |

## 6. Estado del proyecto (ciclo 2)
- Ciclo 1: 97 casos aprobados y 15 hallazgos exploratorios (3 de severidad Alta) → NO-GO.
- Ciclo 2: 13 hallazgos corregidos, 19 casos de regresión (TC-098 a TC-116) y reprueba de las 18 hipótesis → 116 casos aprobados, **GO condicional**.
- Abiertos como riesgo aceptado (D-28, pendiente de ratificar por el Product Owner): FIND-04 y FIND-06.
- Evidencia del ciclo 1 en `resultados_qa/ciclo1/`; verificación contra la versión anterior en `resultados_qa/ciclo2/`.
