# Directorio de empleados

Versión ampliada. Añade a lo que pide la práctica las funciones del sprint 5 (HU-11 a HU-16): consultar, corregir y anular contratos, ver los que terminan entre dos fechas y los solapados, y buscar empleados por nombre. En el sprint 6 (HU-17), los datos pasan de un fichero JSON a una base de datos SQLite, y en el 7 (HU-18), a un servidor PostgreSQL. Los agentes están en inglés desde el inicio del sprint 5. La versión que pide el enunciado está en la rama entrega.

API REST, hecha con FastAPI, para administrar los empleados de una empresa y sus contratos laborales.
Los datos se guardan en una base de datos PostgreSQL.

Se desarrolla por sprints. Con los siete que tiene se puede:

- dar de alta a un empleado;
- consultar un empleado por su id;
- listar los empleados y filtrarlos por cargo, por activo y por nombre;
- actualizar los datos de un empleado;
- dar de baja a un empleado sin borrarlo;
- registrar los contratos de un empleado;
- listar los contratos de un empleado, todos o solo los vencidos;
- consultar, corregir y anular un contrato;
- ver los contratos de toda la empresa que terminan entre dos fechas;
- ver los contratos que se solapan;
- recuperar los datos guardados al volver a arrancar la API.

Los sprints 1 a 4 cubren todo lo que pide el enunciado: ver
[Correspondencia con la rúbrica](#correspondencia-con-la-rúbrica). El 5 añade ideas propias, que el enunciado no
pide: buscar por nombre, consultar, corregir y anular un contrato, ver los que terminan entre dos fechas y ver los
solapados. El 6 cambia el fichero JSON por SQLite, y el 7, SQLite por PostgreSQL. Las respuestas de la API son las
mismas, salvo que el nombre de un empleado ya no puede llevar el carácter nulo. Se ha desarrollado con agile, SDD y TDD,
como se explica en [Metodología](#metodología). El plan completo está en [docs/backlog.md](docs/backlog.md).

## Instalación

Hacen falta Python 3.13 o 3.14 y un servidor PostgreSQL en marcha. Se ha probado con PostgreSQL 18.

### 1. Dependencias

Desde la carpeta del proyecto:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

En Windows, usa `.venv\Scripts\python` en lugar de `.venv/bin/python` en todas las órdenes.

### 2. Bases de datos

Se necesitan dos, que la API no crea: una para la API y otra para las pruebas. En Linux, estas órdenes crean el usuario
`empleados`, piden una contraseña para él y crean las dos bases de datos:

```bash
sudo -u postgres createuser --pwprompt empleados
sudo -u postgres createdb --owner=empleados --encoding=UTF8 --template=template0 empleados
sudo -u postgres createdb --owner=empleados --encoding=UTF8 --template=template0 empleados_test
```

En Windows, usa las mismas órdenes con `-U postgres` en lugar de `sudo -u postgres`; por ejemplo,
`createuser -U postgres --pwprompt empleados`.

Usa solo letras y números en la contraseña: otros símbolos, como `@` o `/`, romperían la dirección.

### 3. Configuración

Copia el fichero de ejemplo y cambia `cambiame` por tu contraseña:

```bash
cp .env.example .env
```

| Variable | Contenido |
|---|---|
| `DATABASE_URL` | Dirección de la base de datos de la API: `postgresql://usuario:contraseña@servidor:puerto/base` |
| `TEST_DATABASE_URL` | Dirección de la base de datos de las pruebas. Su nombre debe acabar en `_test`, porque **las pruebas borran sus datos** |

- Solo se lee el `.env` de la carpeta desde la que se arranca la API.
- Si la variable también existe en el sistema, manda la del sistema, aunque esté vacía.
- `.env` lleva la contraseña y no se sube a git.

## Uso

Con PostgreSQL en marcha, arranca la API desde la carpeta del proyecto. La primera vez crea las tablas:

```bash
.venv/bin/python -m uvicorn app.main:app --reload
```

La API queda en <http://127.0.0.1:8000>, y la documentación interactiva, en
<http://127.0.0.1:8000/docs>.

Arráncala con un solo proceso, sin `--workers`: si dos procesos guardan a la vez, podría repetirse un
email, fallar uno de los cambios con un `500` o perderse, por ejemplo, la anulación de un contrato.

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
| `nombre` | No puede estar vacío ni llevar el carácter nulo. Se guarda sin espacios al principio ni al final |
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

Hay tres filtros opcionales, que se pueden combinar:

| Filtro | Valores |
|---|---|
| `cargo` | `desarrollador`, `analista`, `manager` o `soporte` |
| `activo` | `true` para los activos y `false` para los de baja. También admite formas equivalentes, como `1` y `0` |
| `nombre` | Una parte del nombre. No se distinguen mayúsculas, tildes, diéresis ni cedillas, y la `ñ` equivale a la `n` |

Por ejemplo, los desarrolladores activos:

```bash
curl "http://127.0.0.1:8000/empleados?cargo=desarrollador&activo=true"
```

Y los empleados que se llaman López, que se encuentran también sin la tilde:

```bash
curl "http://127.0.0.1:8000/empleados?nombre=lopez"
```

El texto se busca seguido y en el mismo orden: `ana lopez` encuentra a Ana López, y `lopez ana`, no. No cuentan los
espacios del principio y del final. Las letras con trazo, como `ø` y `ł`, son distintas de `o` y `l`.

Si ningún empleado cumple los filtros, la lista está vacía. Se rechazan con `422` los valores no válidos,
los filtros vacíos (`?cargo=` o `?nombre=`) y cualquier otro parámetro (`?puesto=analista`). Si un filtro se repite,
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
seguir consultando. Sus contratos también se pueden consultar, corregir y anular. Repetir la baja no da error.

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
envían esos u otros campos en el cuerpo, como `anulado`, se ignoran. Un empleado puede tener varios contratos,
también con fechas solapadas: se registran sin avisar y se pueden ver en
[los contratos solapados](#ver-los-contratos-solapados-get-contratossolapados).

### Listar los contratos de un empleado: `GET /empleados/{id}/contratos`

```bash
curl http://127.0.0.1:8000/empleados/1/contratos
```

Devuelve, con código `200`, una lista con los contratos sin anular del empleado, esté activo o de baja, ordenada
por `id_contrato` de menor a mayor. Si no hay ninguno, la lista está vacía: `[]`.

Hay dos filtros opcionales, que se pueden combinar:

| Filtro | Con `true` | Con `false` |
|---|---|---|
| `vencidos` | Los vencidos: su `fecha_fin` es anterior a hoy | Los demás: los que terminan hoy o más adelante y los que no tienen `fecha_fin` |
| `anulados` | Solo los anulados | Solo los que no están anulados, igual que si no se envía |

Por ejemplo, los vencidos:

```bash
curl "http://127.0.0.1:8000/empleados/1/contratos?vencidos=true"
```

«Hoy» es la fecha del equipo donde se ejecuta la API en el momento de la consulta. Como en el listado de
empleados, también se admiten `1` y `0`; se rechazan con `422` los valores no válidos, los filtros vacíos y
cualquier otro parámetro, y si un filtro se repite, solo cuenta el último valor.

### Consultar un contrato: `GET /contratos/{id_contrato}`

```bash
curl http://127.0.0.1:8000/contratos/1
```

Devuelve el contrato con código `200`, aunque esté anulado o su empleado esté de baja.

### Corregir un contrato: `PUT /contratos/{id_contrato}`

```bash
curl -X PUT http://127.0.0.1:8000/contratos/1 \
  -H "Content-Type: application/json" \
  -d '{"fecha_inicio": "2026-01-01", "fecha_fin": "2026-06-30", "salario_anual": 26000, "tipo": "temporal"}'
```

Devuelve, con código `200`, el contrato con los datos nuevos. Hay que enviarlos todos, aunque no cambien, con las
mismas condiciones que al registrarlo. Si el tipo es `indefinido` y no se envía `fecha_fin`, el contrato queda sin
fecha de fin.

El `id_contrato` y el empleado no cambian nunca. Si se envían esos u otros campos en el cuerpo, se ignoran. Un
contrato anulado no se puede corregir.

### Anular un contrato: `DELETE /contratos/{id_contrato}`

```bash
curl -X DELETE http://127.0.0.1:8000/contratos/1
```

Devuelve, con código `200`, el contrato con un campo más, `anulado`, a `true`. Los contratos sin anular no llevan ese
campo.

El contrato no se borra: se puede consultar por su id, pero solo aparece en los listados con `anulados=true` y no
cuenta como solapado. La anulación no se puede deshacer. Repetirla no da error.

### Ver los contratos que terminan entre dos fechas: `GET /contratos`

```bash
curl "http://127.0.0.1:8000/contratos?fin_desde=2026-06-01&fin_hasta=2026-07-31"
```

Devuelve, con código `200`, una lista con los contratos de toda la empresa cuya `fecha_fin` está entre las dos fechas,
ambas incluidas, ordenada por `id_contrato` de menor a mayor. Los contratos sin `fecha_fin` no aparecen nunca.
Si has anulado el contrato 1 con el ejemplo anterior, añade `&anulados=true` para verlo.

| Parámetro | Condiciones |
|---|---|
| `fin_desde` | Obligatorio, con la forma `AAAA-MM-DD` |
| `fin_hasta` | Obligatorio, con la misma forma, y nunca anterior a `fin_desde` |
| `anulados` | Opcional. Con `true` devuelve solo los anulados; si no se envía, solo los que no lo están |

Cualquier otro parámetro se rechaza con `422`.

### Ver los contratos solapados: `GET /contratos/solapados`

```bash
curl http://127.0.0.1:8000/contratos/solapados
```

Dos contratos sin anular del mismo empleado se solapan si tienen al menos un día en común. Devuelve, con código
`200`, una lista con cada pareja y los días que comparten. Por ejemplo, si Ana tuviera los contratos 1 y 3 sin anular:

```json
[
  {
    "id_empleado": 1,
    "id_contrato_menor": 1,
    "id_contrato_mayor": 3,
    "primer_dia": "2026-03-01",
    "ultimo_dia": "2026-06-30"
  }
]
```

`ultimo_dia` es `null` si ninguno de los dos contratos tiene fecha de fin. Si no hay solapes, la lista está vacía. No
admite ningún parámetro.

### Errores

| Código | Cuándo |
|---|---|
| `400` | No se puede leer el cuerpo de la petición, por ejemplo porque no está en UTF-8 |
| `404` | No hay ningún empleado o ningún contrato con ese id |
| `409` | Ya existe otro empleado con ese email, se registra un contrato de un empleado de baja o se corrige un contrato anulado |
| `422` | Falta un campo o algún dato no es válido, el JSON está mal escrito o se envía sin `Content-Type: application/json`. También si el id de la ruta no es un número entero, o si un listado recibe un filtro no válido o vacío o un parámetro desconocido, o le falta una fecha obligatoria |
| `500` | No se ha podido guardar un cambio, y los datos anteriores se conservan. También si no se pueden leer los datos que necesita la petición, por ejemplo porque PostgreSQL está parado: ver [Datos](#datos) |

Una petición rechazada no guarda nada. Si tiene varios errores, primero se avisa de los datos no válidos,
después de que el empleado o el contrato no existe y por último del `409`: el email repetido al actualizar, el
empleado de baja al registrar un contrato o el contrato anulado al corregirlo.

## Datos

Los empleados y sus contratos se guardan en la base de datos PostgreSQL de `DATABASE_URL`, en dos tablas, `empleados` y
`contratos`. Cada petición lee los datos de la base de datos y cada cambio se guarda en el momento. Dar de baja a un
empleado conserva sus contratos, y anular un contrato no lo borra: se guarda con `anulado` a `true`.

Los datos de versiones anteriores, en `db/empleados.db` o `db/empleados.json`, no se importan ni se modifican.

Al arrancar:

- **Si no existe ninguna de las dos tablas**, la API las crea vacías.
- **Si existen las dos**, comprueba todos los datos sin cambiarlos.
- **Si solo existe una o hay datos no válidos**, como un salario 0, un id repetido o un contrato de un empleado que no
  existe, la API no arranca y no modifica nada. Hay que corregir los datos o restaurar una copia.

Si la API no arranca, el aviso dice por qué:

| Aviso | Qué revisar |
|---|---|
| `Falta la variable DATABASE_URL o está vacía` | El `.env`, y que se arranque desde la carpeta del proyecto |
| `No se puede conectar con la base de datos` | Que PostgreSQL esté en marcha, y la dirección, el usuario y la contraseña. El aviso no muestra la dirección, para no enseñar la contraseña |
| `No se pueden crear las tablas en la base de datos` | Que el usuario tenga permiso para crear tablas |
| `No se puede leer la base de datos` | Que el usuario tenga permiso de lectura y que otro programa no tenga las tablas bloqueadas |
| `Base de datos dañada` | Que estén las dos tablas, con todas sus columnas y con datos válidos |

Con la API en marcha:

- **Si PostgreSQL se para**, las peticiones que necesitan los datos responden `500`. Cuando vuelve, la API sigue
  funcionando sin reiniciarla.
- **Si un guardado falla o se corta a medias**, no se pierde ni se mezcla ningún dato: quedan completos los de antes o
  los de después del cambio. Si la conexión se corta justo al confirmar, la respuesta puede ser `500` con el cambio ya
  guardado: consulta el dato antes de repetirlo.
- **Si se puede leer, pero no escribir**, las consultas funcionan y solo fallan los cambios.
- **Si el servidor no contesta u otro programa tiene bloqueadas las tablas**, la API espera unos 5 segundos antes de
  fallar.
- **Si aparece un daño**, solo fallan las peticiones que necesitan los datos dañados. La base de datos entera se
  comprueba al arrancar.

Las copias de seguridad se hacen con las herramientas de PostgreSQL, como `pg_dump`; la API no las hace.

## Pruebas

```bash
.venv/bin/python -m pytest -v
.venv/bin/python -m mypy app
```

Las pruebas necesitan PostgreSQL en marcha y usan solo la base de datos de `TEST_DATABASE_URL`, **cuyos datos borran**.
Para no tocar la de la API, no se ejecuta ninguna si falta esa variable, si el nombre de la base de datos no acaba en
`_test` o si es la misma que la de `DATABASE_URL`.

Tardan unos 3 minutos, sobre todo porque algunas esperan a que venza un bloqueo. No ejecutes dos veces las pruebas a la
vez: comparten la base de datos. Si tu servidor acepta cualquier contraseña, se omiten las que prueban una incorrecta.

## Estructura

| Ruta | Contenido |
|---|---|
| `app/main.py` | Arranque de la API y respuesta a los datos no válidos |
| `app/models.py` | Modelos de datos y validaciones |
| `app/routers/empleados.py` | Endpoints de empleados |
| `app/routers/contratos.py` | Endpoints de contratos |
| `app/storage.py` | Lectura y guardado de los datos en PostgreSQL |
| `.env.example` | Ejemplo de configuración, para copiarlo como `.env` |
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
| 5. Pruebas con pytest y `TestClient` | `tests/` | 506 pruebas, todas en verde. Necesitan PostgreSQL en marcha: ver [Instalación](#instalación). Las cuatro que pide el enunciado: alta correcta (`test_ca01_…`), validación rechazada (`test_ca03_04_…`), listado con filtros (`test_ca71_filtros_combinados`) y registro de contrato (`test_ca105_…`) |

El enunciado también pide guardar los datos en `empleados.json`. Esta versión los guarda en PostgreSQL por decisión
propia; la que usa JSON, y no necesita ningún servidor, está en la rama `entrega`. La persistencia está en `app/storage.py`, y la comprueban, por ejemplo,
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
| ¿Dónde van los ficheros? | El código, en el paquete `app/`, y los datos, en PostgreSQL, fuera del proyecto | El enunciado recomienda una estructura; se respeta la división y se separan código, datos y pruebas |

El resto de las decisiones está en la sección 9 de [docs/spec.md](docs/spec.md).

## Metodología

La práctica se ha realizado desde el principio con tres metodologías que se complementan: **agile** decide qué se
hace en cada momento, **SDD** define con exactitud qué debe hacer y **TDD** comprueba que lo hace.

### Agile: trabajo por sprints

El enunciado se convirtió en diez historias de usuario, repartidas en cuatro sprints. Después se añadieron seis más,
con ideas propias, en un quinto sprint, y otras dos para cambiar dónde se guardan los datos: SQLite en el sexto y
PostgreSQL en el séptimo. Todas están en [docs/backlog.md](docs/backlog.md), y cada sprint termina con una versión que
funciona:

| Sprint | Objetivo | Historias | Pruebas acumuladas |
|---|---|---|---|
| [1](docs/sprints/sprint-01.md) | Dar de alta empleados, consultarlos y recuperarlos al arrancar | HU-01 a HU-03 | 75 |
| [2](docs/sprints/sprint-02.md) | Listar y filtrar empleados | HU-04 y HU-05 | 91 |
| [3](docs/sprints/sprint-03.md) | Actualizar y dar de baja empleados | HU-06 y HU-07 | 132 |
| [4](docs/sprints/sprint-04.md) | Registrar y consultar contratos | HU-08 a HU-10 | 228 |
| [5](docs/sprints/sprint-05.md) | Consultar, corregir y anular contratos, ver los que terminan entre dos fechas y los solapados, y buscar empleados por nombre | HU-11 a HU-16 | 413 |
| [6](docs/sprints/sprint-06.md) | Guardar los datos en SQLite, sin cambiar las respuestas de la API | HU-17 | 500 |
| [7](docs/sprints/sprint-07.md) | Guardar los datos en un servidor PostgreSQL, configurado fuera del código | HU-18 | 506 |

Antes hubo un sprint 0, con el esqueleto vacío del proyecto. Cada sprint se cerró con una revisión de lo que había
funcionado y de lo que convenía cambiar. Por ejemplo, en el sprint 1 la especificación se reabrió varias veces por
casos límite; de ahí salió una norma para distinguir los fallos reales de los casos artificiosos, y en los
sprints siguientes la revisión de calidad no encontró ningún fallo grave. En el sprint 5, la revisión del plan
descubrió que un criterio no se comprobaba de verdad, y se corrigió en la especificación antes de escribir las pruebas.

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
