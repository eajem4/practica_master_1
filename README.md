# Directorio de empleados

Versión de entrega. Contiene todo lo que pide la práctica, desarrollado en los sprints 1 a 4. Las ampliaciones están en otras ramas: ampliacion (funciones nuevas).

API REST, hecha con FastAPI, para administrar los empleados de una empresa y sus contratos laborales.
Los datos se guardan en un fichero JSON.

Se desarrolla por sprints. Con los sprints 1 a 4 se puede:

- dar de alta a un empleado;
- consultar un empleado por su id;
- listar los empleados y filtrarlos por cargo, por activo o por los dos a la vez;
- actualizar los datos de un empleado;
- dar de baja a un empleado sin borrarlo;
- registrar los contratos de un empleado;
- listar los contratos de un empleado, todos o solo los vencidos;
- recuperar los datos guardados al volver a arrancar la API.

Con ellos se cubre todo lo que pide el enunciado: ver
[Correspondencia con la rúbrica](#correspondencia-con-la-rúbrica). Se ha desarrollado con agile, SDD y TDD, como se
explica en [Metodología](#metodología). El plan completo está en [docs/backlog.md](docs/backlog.md).

## Instalación

Hace falta Python 3.13 o 3.14. Desde la carpeta del proyecto:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

En Windows, usa `.venv\Scripts\python` en lugar de `.venv/bin/python` en todas las órdenes.

## Uso

Arranca la API desde la carpeta del proyecto:

```bash
.venv/bin/python -m uvicorn app.main:app --reload
```

La API queda en <http://127.0.0.1:8000>, y la documentación interactiva, en
<http://127.0.0.1:8000/docs>.

Arráncala con un solo proceso, sin `--workers`: cada proceso tendría su propia copia de los datos y
podrían repetirse ids o perderse cambios.

### Dar de alta a un empleado: `POST /empleados`

```bash
curl -X POST http://127.0.0.1:8000/empleados \
  -H "Content-Type: application/json" \
  -d '{"nombre": "Ana López", "email": "ana@empresa.com", "cargo": "desarrollador"}'
```

Respuesta, con código `201`:

```json
{
  "id": 1,
  "nombre": "Ana López",
  "email": "ana@empresa.com",
  "cargo": "desarrollador",
  "activo": true
}
```

Los tres campos son obligatorios:

| Campo | Condiciones |
|---|---|
| `nombre` | No puede estar vacío. Se guarda sin espacios al principio ni al final |
| `email` | Debe ser válido y no estar repetido, sin distinguir mayúsculas. Se guarda en minúsculas |
| `cargo` | `desarrollador`, `analista`, `manager` o `soporte` |

El sistema asigna el `id`, y todo empleado empieza activo. Si se envían `id`, `activo` u otros campos,
se ignoran.

### Consultar un empleado: `GET /empleados/{id}`

```bash
curl http://127.0.0.1:8000/empleados/1
```

Devuelve los datos del empleado con código `200`, esté activo o de baja.

### Listar los empleados: `GET /empleados`

```bash
curl http://127.0.0.1:8000/empleados
```

Devuelve, con código `200`, una lista con todos los empleados, activos y de baja, ordenada por `id` de
menor a mayor. Si no hay ninguno, la lista está vacía: `[]`.

Hay dos filtros opcionales, que se pueden combinar:

| Filtro | Valores |
|---|---|
| `cargo` | `desarrollador`, `analista`, `manager` o `soporte` |
| `activo` | `true` para los activos y `false` para los de baja. También admite formas equivalentes, como `1` y `0` |

Por ejemplo, los desarrolladores activos:

```bash
curl "http://127.0.0.1:8000/empleados?cargo=desarrollador&activo=true"
```

Si ningún empleado cumple los filtros, la lista está vacía. Se rechazan con `422` los valores no válidos,
los filtros vacíos (`?cargo=`) y cualquier otro parámetro (`?puesto=analista`). Si un filtro se repite,
solo cuenta el último valor.

### Actualizar un empleado: `PUT /empleados/{id}`

```bash
curl -X PUT http://127.0.0.1:8000/empleados/1 \
  -H "Content-Type: application/json" \
  -d '{"nombre": "Ana López", "email": "ana@empresa.com", "cargo": "manager", "activo": true}'
```

Devuelve, con código `200`, el empleado con los datos nuevos.

Hay que enviar siempre los cuatro datos, aunque no cambien. `nombre`, `email` y `cargo` siguen las mismas
condiciones que en el alta; el email puede ser el que ya tenía el empleado, pero no el de otro, aunque esté
de baja. `activo` solo admite `true` o `false`, sin comillas: con `true` se reactiva a un empleado que
estaba de baja.

El `id` no cambia nunca. Si se envían `id` u otros campos en el cuerpo, se ignoran.

### Dar de baja a un empleado: `DELETE /empleados/{id}`

```bash
curl -X DELETE http://127.0.0.1:8000/empleados/1
```

Devuelve, con código `200`, el empleado con `activo` a `false`. No se borra: conserva sus datos y se puede
seguir consultando. Repetir la baja no da error.

### Registrar un contrato: `POST /empleados/{id}/contratos`

```bash
curl -X POST http://127.0.0.1:8000/empleados/1/contratos \
  -H "Content-Type: application/json" \
  -d '{"fecha_inicio": "2026-01-01", "fecha_fin": "2026-06-30", "salario_anual": 24000.5, "tipo": "temporal"}'
```

Respuesta, con código `201`:

```json
{
  "fecha_inicio": "2026-01-01",
  "salario_anual": 24000.5,
  "tipo": "temporal",
  "fecha_fin": "2026-06-30",
  "id_contrato": 1,
  "id_empleado": 1
}
```

El empleado debe estar activo. Si lo has dado de baja con el ejemplo anterior, reactívalo primero con `PUT` y
`activo` a `true`.

| Campo | Condiciones |
|---|---|
| `fecha_inicio` | Obligatoria. Texto con la forma `AAAA-MM-DD`, sin hora |
| `fecha_fin` | Obligatoria si el tipo es `temporal` o `prácticas`, y opcional si es `indefinido`. Con la misma forma, y nunca anterior a `fecha_inicio` |
| `salario_anual` | Obligatorio. Número mayor que 0, sin comillas |
| `tipo` | Obligatorio. `indefinido`, `temporal` o `prácticas`, con tilde |

Un contrato sin fecha de fin se devuelve con `fecha_fin` a `null`; enviarla así equivale a no enviarla.

El sistema asigna el `id_contrato`, que no se repite entre empleados, y toma el `id_empleado` de la ruta. Si se
envían esos u otros campos en el cuerpo, se ignoran. Un empleado puede tener varios contratos, también con
fechas solapadas.

### Listar los contratos de un empleado: `GET /empleados/{id}/contratos`

```bash
curl http://127.0.0.1:8000/empleados/1/contratos
```

Devuelve, con código `200`, una lista con los contratos del empleado, esté activo o de baja, ordenada por
`id_contrato` de menor a mayor. Si no tiene ninguno, la lista está vacía: `[]`.

Con el filtro opcional `vencidos` se eligen solo algunos:

| Valor | Contratos que devuelve |
|---|---|
| `true` | Los vencidos: su `fecha_fin` es anterior a hoy |
| `false` | Los demás: los que terminan hoy o más adelante y los que no tienen `fecha_fin` |

Por ejemplo, los vencidos:

```bash
curl "http://127.0.0.1:8000/empleados/1/contratos?vencidos=true"
```

«Hoy» es la fecha del equipo donde se ejecuta la API en el momento de la consulta. Como en el listado de
empleados, también se admiten `1` y `0`; se rechazan con `422` los valores no válidos, el filtro vacío y
cualquier otro parámetro, y si el filtro se repite, solo cuenta el último valor.

### Errores

| Código | Cuándo |
|---|---|
| `400` | No se puede leer el cuerpo de la petición, por ejemplo porque no está en UTF-8 |
| `404` | No hay ningún empleado con ese id |
| `409` | Ya existe otro empleado con ese email, o se registra un contrato de un empleado de baja |
| `422` | Falta un campo o algún dato no es válido, el JSON está mal escrito o se envía sin `Content-Type: application/json`. También si el id de la ruta no es un número entero, o si un listado recibe un filtro no válido o vacío o un parámetro desconocido |
| `500` | No se ha podido guardar el alta, la actualización, la baja o el contrato. Los datos anteriores se conservan |

Una petición rechazada no guarda nada. Si tiene varios errores, primero se avisa de los datos no válidos,
después de que el empleado no existe y por último del `409`: el email repetido al actualizar o el empleado de
baja al registrar un contrato.

## Datos

Los empleados y sus contratos se guardan en `db/empleados.json` después de cada alta, actualización, baja o
registro de un contrato, y se cargan al arrancar. Dar de baja a un empleado conserva sus contratos.

- **Si el fichero no existe**, la API empieza con el directorio vacío y lo crea en la primera alta. La
  carpeta `db/` debe existir.
- **Si el fichero está dañado**, la API no arranca, muestra `Fichero de datos dañado` con su ruta y no lo
  modifica. Hay que corregirlo o restaurar una copia. También lo está si un contrato no cumple las
  condiciones del registro, repite el `id_contrato` o es de un empleado que no existe.
- **Si un guardado falla o la API se cierra a medias**, el fichero nunca queda incompleto. La protección
  no cubre un corte de luz.

Si editas el fichero a mano, hazlo con la API parada: solo se lee al arrancar, y el siguiente cambio lo
sobrescribe.

## Pruebas

```bash
.venv/bin/python -m pytest -v
.venv/bin/python -m mypy app
```

Las pruebas usan un fichero temporal y no tocan `db/empleados.json`. En Windows se omiten las seis que
simulan un fallo de escritura.

## Estructura

| Ruta | Contenido |
|---|---|
| `app/main.py` | Arranque de la API y respuesta a los datos no válidos |
| `app/models.py` | Modelos de datos y validaciones |
| `app/routers/empleados.py` | Endpoints de empleados |
| `app/routers/contratos.py` | Endpoints de contratos |
| `app/storage.py` | Carga y guardado de los datos |
| `db/empleados.json` | Datos guardados |
| `tests/` | Pruebas |
| `mypy.ini` | Configuración de la comprobación de tipos |
| `docs/` | Enunciado, backlog, especificación y sprints |

El comportamiento exacto de la API está en [docs/spec.md](docs/spec.md), y la forma de trabajar del
proyecto, en [AGENTS.md](AGENTS.md).

## Correspondencia con la rúbrica

| Criterio | Dónde se cumple | Pruebas que lo demuestran, entre otras |
|---|---|---|
| 1. Modelo Empleado: campos, y rechazo de email inválido y cargo fuera del enum | `app/models.py` | `test_ca01_alta_devuelve_201_y_el_empleado`, `test_ca03_04_05_06_07_08_09_35_alta_no_valida_da_422_y_no_guarda` |
| 2. Modelo Contrato y relación con un empleado existente | `app/models.py`, `app/routers/contratos.py` | `test_ca105_registro_devuelve_201_y_el_contrato`, `test_ca111_registro_para_un_id_inexistente_da_404_y_no_guarda` |
| 3. Endpoints de empleados: `POST`, `GET` lista, `GET` por id, `PUT` y `DELETE` | `app/routers/empleados.py` | `test_ca62_listado_devuelve_a_todos_los_dados_de_alta`, `test_ca22_39_id_inexistente_da_404`, `test_ca78_actualizacion_devuelve_y_conserva_los_datos_nuevos`, `test_ca96_baja_deja_al_empleado_inactivo_y_consultable` |
| 4. Endpoints de contratos, con filtro `vencidos=true` | `app/routers/contratos.py` | `test_ca140_listado_solo_contiene_los_contratos_del_empleado`, `test_ca147_148_153_154_155_156_160_161_filtro_vencidos` |
| 5. Pruebas con pytest y `TestClient` | `tests/` | 228 pruebas, todas en verde. Las cuatro que pide el enunciado: alta correcta (`test_ca01_…`), validación rechazada (`test_ca03_04_…`), listado con filtros (`test_ca71_filtros_combinados`) y registro de contrato (`test_ca105_…`) |

La persistencia en JSON, que también pide el enunciado, está en `app/storage.py`. La comprueban, por ejemplo,
`test_ca10_alta_se_conserva_al_volver_a_arrancar` y `test_ca108_contratos_se_conservan_al_volver_a_arrancar`.

## Decisiones donde el enunciado no era claro

| Duda | Decisión | Motivo |
|---|---|---|
| ¿`id` entero o UUID? | Entero, correlativo desde 1 | El enunciado admite los dos, y es más fácil de leer y de probar |
| ¿Se puede repetir un email? | No: se responde `409`. No se distinguen mayúsculas | El email identifica a una persona |
| ¿Qué se envía en `PUT`? | Los cuatro datos, también `activo` | `PUT` reemplaza el recurso completo, y así se puede reactivar a un empleado |
| ¿Cuándo es obligatoria `fecha_fin`? | Con `temporal` y `prácticas`; es opcional con `indefinido` | Un contrato indefinido no tiene por qué tener fin |
| ¿Se puede registrar un contrato a un empleado de baja? | No: se responde `409`. Sus contratos anteriores se conservan | Primero hay que reactivarlo |
| ¿Cuándo está vencido un contrato? | Cuando su `fecha_fin` es anterior a hoy | El último día todavía está en vigor |
| ¿`prácticas` lleva tilde? | Sí | Es como lo escribe el enunciado |
| ¿Dónde van los ficheros? | El código, en el paquete `app/`, y los datos, en `db/empleados.json` | El enunciado recomienda una estructura; se respeta la división y se separan código, datos y pruebas |

El resto de las decisiones está en la sección 9 de [docs/spec.md](docs/spec.md).

## Metodología

La práctica se ha realizado desde el principio con tres metodologías que se complementan: **agile** decide qué se
hace en cada momento, **SDD** define con exactitud qué debe hacer y **TDD** comprueba que lo hace.

### Agile: trabajo por sprints

El enunciado se convirtió en diez historias de usuario, recogidas en [docs/backlog.md](docs/backlog.md), y se
repartió en cuatro sprints. Cada uno terminó con una versión que funciona:

| Sprint | Objetivo | Historias | Pruebas acumuladas |
|---|---|---|---|
| [1](docs/sprints/sprint-01.md) | Dar de alta empleados, consultarlos y recuperarlos al arrancar | HU-01 a HU-03 | 75 |
| [2](docs/sprints/sprint-02.md) | Listar y filtrar empleados | HU-04 y HU-05 | 91 |
| [3](docs/sprints/sprint-03.md) | Actualizar y dar de baja empleados | HU-06 y HU-07 | 132 |
| [4](docs/sprints/sprint-04.md) | Registrar y consultar contratos | HU-08 a HU-10 | 228 |

Antes hubo un sprint 0, con el esqueleto vacío del proyecto. Cada sprint se cerró con una revisión de lo que había
funcionado y de lo que convenía cambiar. Por ejemplo, en el sprint 1 la especificación se reabrió varias veces por
casos límite; de ahí salió una norma para distinguir los fallos reales de los casos artificiosos, y los tres
sprints siguientes se cerraron sin ningún fallo grave en la revisión de calidad.

Es un proceso inspirado en Scrum, no Scrum completo: no hay plazos fijos ni reuniones, porque es un trabajo
individual.

### SDD: primero la especificación

SDD significa desarrollo guiado por especificación. En cada sprint, antes de programar, se amplió
[docs/spec.md](docs/spec.md) con lo que la API debía hacer: datos, respuestas, errores y criterios de aceptación.
Un cambio de comportamiento entra siempre por la especificación, nunca directamente por el código.

Cada requisito se puede seguir de principio a fin. Por ejemplo, el alta de un empleado:

```text
HU-01 (historia) → CA-01 (criterio de aceptación) → S1-T01 (tarea) → test_ca01_… (prueba) → app/ (código)
```

### TDD: la prueba antes que el código

TDD significa desarrollo guiado por pruebas. Cada sprint siguió sus tres fases, que se pueden ver en el historial
de git:

1. **Rojo:** se escriben las pruebas de los criterios nuevos y fallan, porque la función aún no existe.
2. **Verde:** se programa lo necesario para que pasen, sin romper las anteriores.
3. **Refactor:** se mejora el código, con tipos y documentación, sin cambiar lo que hace.

El nombre de cada prueba empieza por los criterios que comprueba.

### Subagentes

El trabajo lo hicieron siete subagentes de Claude Code, cada uno con una función y con permiso para escribir solo en
su parte. Se lanzaron a mano, uno a uno, y el autor revisó y aprobó cada paso antes de seguir:

| Subagente | Función |
|---|---|
| `product-owner` | Convierte el enunciado en historias, y planifica y cierra cada sprint |
| `arquitecto` | Escribe la especificación y las tareas |
| `tester` | Escribe las pruebas antes que el código |
| `desarrollador` | Programa hasta que pasan |
| `refactorizador` | Mejora el código sin cambiar su comportamiento |
| `qa-tester` | Comprueba que el código cumple la especificación |
| `criticator` | Comprueba que el resultado es lo que se pidió |

Quien construye no se evalúa a sí mismo: los dos últimos solo revisan. Un ejemplo de su utilidad: en el sprint 1, el
`qa-tester` descubrió que un alta con ciertos caracteres no válidos podía vaciar el fichero de datos, y se corrigió
antes de cerrar el sprint.

Las normas del equipo están en [AGENTS.md](AGENTS.md), y las de cada subagente, en `.claude/agents/`.
