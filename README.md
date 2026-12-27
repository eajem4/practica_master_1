# Directorio de empleados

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

Con ellos se cubre todo lo que pide el enunciado. El plan completo está en [docs/backlog.md](docs/backlog.md).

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
