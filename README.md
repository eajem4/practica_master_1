# Directorio de empleados

Versión ampliada. Añade a lo que pide la práctica las funciones del sprint 5 (HU-11 a HU-16): consultar, corregir y anular contratos, ver los que terminan entre dos fechas y los solapados, y buscar empleados por nombre. En el sprint 6 (HU-17), los datos pasan de un fichero JSON a una base de datos SQLite. Los agentes están en inglés desde el inicio del sprint 5. La versión que pide el enunciado está en la rama entrega.

API REST, hecha con FastAPI, para administrar los empleados de una empresa y sus contratos laborales.
Los datos se guardan en una base de datos SQLite.

Se desarrolla por sprints. Con los seis que tiene se puede:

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
solapados. El 6 cambia el fichero JSON por SQLite, sin cambiar las respuestas de la API. Se ha desarrollado con agile,
SDD y TDD, como se explica en [Metodología](#metodología). El plan completo está en [docs/backlog.md](docs/backlog.md).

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
| `500` | No se ha podido guardar un cambio, y los datos anteriores se conservan. También si no se pueden leer los datos que necesita la petición: ver [Datos](#datos) |

Una petición rechazada no guarda nada. Si tiene varios errores, primero se avisa de los datos no válidos,
después de que el empleado o el contrato no existe y por último del `409`: el email repetido al actualizar, el
empleado de baja al registrar un contrato o el contrato anulado al corregirlo.

## Datos

Los empleados y sus contratos se guardan en `db/empleados.db`, una base de datos SQLite con dos tablas,
`empleados` y `contratos`. No hace falta instalar nada: SQLite viene con Python. Cada petición lee los datos
del fichero y cada cambio se guarda en el momento. Dar de baja a un empleado conserva sus contratos, y anular
un contrato no lo borra: se guarda con `anulado` a 1.

Al arrancar:

- **Si el fichero no existe**, la API lo crea vacío, y también la carpeta `db/` si falta. Los datos de un
  `db/empleados.json` de versiones anteriores no se importan.
- **Si el fichero está dañado**, la API no arranca, muestra `Fichero de datos dañado` con su ruta y no lo
  modifica. Hay que corregirlo o restaurar una copia. También está dañado si le falta una tabla o si tiene
  datos no válidos, como un salario 0, un id repetido o un contrato de un empleado que no existe.
- **Si no se puede crear o leer**, por ejemplo por falta de permiso o porque otro programa lo tiene bloqueado,
  la API tampoco arranca, y el aviso lo distingue de un fichero dañado: `No se puede crear el fichero de datos`
  o `No se puede leer el fichero de datos`.

Para crear el fichero, el disco debe admitir enlaces duros. Algunos no los admiten, como las memorias USB en exFAT:
ahí la API no puede crearlo y no arranca.

Con la API en marcha:

- **Si un guardado falla o la API se cierra a medias**, no se pierde ni se mezcla ningún dato: quedan completos
  los de antes o los de después del cambio. La protección no cubre un corte de luz.
- **Si el fichero se borra o no se puede leer**, las peticiones que necesitan los datos responden `500` y no se
  crea otro. Al terminar un bloqueo o recuperar el permiso se puede seguir sin reiniciar.
- **Si se puede leer, pero no escribir**, las consultas funcionan y solo fallan los cambios.
- **Si otro programa lo tiene bloqueado**, la API espera unos 5 segundos antes de fallar.
- **Si aparece un daño**, solo fallan las peticiones que necesitan los datos dañados. El fichero entero se
  comprueba al arrancar.

Para copiar, restaurar o editar el fichero con otro programa, para antes la API. Si al lado hay un
`empleados.db-journal`, es de una escritura interrumpida, y SQLite lo necesita para recuperar los datos:

- **Al hacer una copia**, arranca y para antes la API, para que los recupere, o copia los dos ficheros juntos.
- **Al restaurar una copia**, aparta el fichero actual junto con su `empleados.db-journal`. Si ese diario se queda
  al lado de la copia, la daña.
- **Si solo queda el diario**, sin `empleados.db`, la API lo borra al crear el fichero nuevo.

## Pruebas

```bash
.venv/bin/python -m pytest -v
.venv/bin/python -m mypy app
```

Las pruebas usan un fichero temporal y no tocan `db/empleados.db`. Tardan unos 40 segundos, porque algunas
esperan a que venza un bloqueo. En Windows se omiten las que simulan un disco lleno o una interrupción. Las que
quitan permisos se omiten si el sistema no los aplica, como ocurre con `root`: ejecútalas con un usuario normal.

## Estructura

| Ruta | Contenido |
|---|---|
| `app/main.py` | Arranque de la API y respuesta a los datos no válidos |
| `app/models.py` | Modelos de datos y validaciones |
| `app/routers/empleados.py` | Endpoints de empleados |
| `app/routers/contratos.py` | Endpoints de contratos |
| `app/storage.py` | Lectura y guardado de los datos en SQLite |
| `db/empleados.db` | Datos guardados. Se crea al arrancar la API |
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
| 5. Pruebas con pytest y `TestClient` | `tests/` | 500 pruebas, todas en verde. Las cuatro que pide el enunciado: alta correcta (`test_ca01_…`), validación rechazada (`test_ca03_04_…`), listado con filtros (`test_ca71_filtros_combinados`) y registro de contrato (`test_ca105_…`) |

El enunciado también pide guardar los datos en `empleados.json`. Esta versión los guarda en SQLite por decisión
propia; la que usa JSON está en la rama `entrega`. La persistencia está en `app/storage.py`, y la comprueban, por ejemplo,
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
| ¿Dónde van los ficheros? | El código, en el paquete `app/`, y los datos, en `db/empleados.db` | El enunciado recomienda una estructura; se respeta la división y se separan código, datos y pruebas |

El resto de las decisiones está en la sección 9 de [docs/spec.md](docs/spec.md).

## Metodología

La práctica se ha realizado desde el principio con tres metodologías que se complementan: **agile** decide qué se
hace en cada momento, **SDD** define con exactitud qué debe hacer y **TDD** comprueba que lo hace.

### Agile: trabajo por sprints

El enunciado se convirtió en diez historias de usuario, repartidas en cuatro sprints. Después se añadieron seis más,
con ideas propias, en un quinto sprint, y una en el sexto, para guardar los datos en SQLite. Todas están en [docs/backlog.md](docs/backlog.md), y cada sprint termina con
una versión que funciona:

| Sprint | Objetivo | Historias | Pruebas acumuladas |
|---|---|---|---|
| [1](docs/sprints/sprint-01.md) | Dar de alta empleados, consultarlos y recuperarlos al arrancar | HU-01 a HU-03 | 75 |
| [2](docs/sprints/sprint-02.md) | Listar y filtrar empleados | HU-04 y HU-05 | 91 |
| [3](docs/sprints/sprint-03.md) | Actualizar y dar de baja empleados | HU-06 y HU-07 | 132 |
| [4](docs/sprints/sprint-04.md) | Registrar y consultar contratos | HU-08 a HU-10 | 228 |
| [5](docs/sprints/sprint-05.md) | Consultar, corregir y anular contratos, ver los que terminan entre dos fechas y los solapados, y buscar empleados por nombre | HU-11 a HU-16 | 413 |
| [6](docs/sprints/sprint-06.md) | Guardar los datos en SQLite, sin cambiar las respuestas de la API | HU-17 | 500 |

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
