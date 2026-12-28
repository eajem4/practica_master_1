# SPEC — Directorio de empleados

**Versión:** 7.3
**Estado:** Aprobada (2026-12-28)
**Última actualización:** 2026-12-28

## 1. Objetivo

API REST para que el responsable de personal administre el directorio de empleados de la empresa y sus
contratos laborales. Permite dar de alta empleados, consultarlos por su id, listarlos con filtros o sin ellos,
buscarlos por nombre, actualizarlos y darlos de baja sin borrarlos. También permite registrar los contratos de un
empleado y consultarlos, todos o solo los vencidos; consultar, corregir y anular un contrato, y ver en toda la
empresa los que terminan entre dos fechas y los que se solapan. Todo se recupera al volver a arrancar la API,
porque los datos se guardan en una base de datos PostgreSQL, cuya dirección se configura fuera del código.

## 2. Alcance

### Incluido

- Alta de un empleado, con validación de sus datos (HU-01).
- Consulta de un empleado por su id (HU-02).
- Listado de los empleados, ordenado por id (HU-04), con filtro por cargo, por activo o por los dos (HU-05).
- Actualización de todos los datos de un empleado, salvo su id (HU-06).
- Baja lógica de un empleado, que sigue en el directorio (HU-07).
- Registro de un contrato de un empleado activo, con validación de sus datos (HU-08).
- Listado de los contratos de un empleado, ordenado por id_contrato (HU-09), con filtro por vencidos (HU-10).
- Consulta de un contrato por su id_contrato (HU-11).
- Corrección de los datos de un contrato, salvo su id_contrato y su empleado (HU-12).
- Anulación de un contrato, que sigue guardado y deja de aparecer en los listados si no se piden los anulados (HU-13).
- Listado de los contratos de toda la empresa que terminan entre dos fechas (HU-14).
- Búsqueda de empleados por una parte del nombre, dentro del listado (HU-15).
- Consulta de los contratos solapados de toda la empresa (HU-16).
- Guardado en una base de datos PostgreSQL tras cada alta, actualización, baja y registro, corrección o anulación de
  contrato (HU-01, HU-06, HU-07, HU-08, HU-12, HU-13, HU-17, HU-18), y recuperación de los datos al arrancar (HU-03,
  HU-17, HU-18).
- Configuración de la conexión con la variable `DATABASE_URL`, del sistema o de `.env` (HU-18).

### Fuera de alcance

Con el sprint 4 no queda ningún requisito del enunciado sin especificar. El sprint 5 añade ideas del humano que el
enunciado no pide. Los datos se guardan en PostgreSQL en lugar del `empleados.json` del enunciado, por decisión del
humano (HU-18); el sprint 6 los guardaba en SQLite (HU-17).

Queda fuera borrar empleados de forma definitiva, actualizar solo algunos datos sin enviar los demás
(HU-06-C8), proteger los datos ante un corte de luz, que depende del servidor PostgreSQL, y, en el listado, buscar por
email, elegir el orden y repartirlo en páginas, porque no lo pide el enunciado. Por el mismo motivo
queda fuera borrar contratos de forma definitiva y filtrarlos por otros datos, como el tipo.

Tampoco se puede deshacer una anulación (HU-13-C18), cambiar un contrato de empleado (HU-12-C7), corregir solo algunos
datos de un contrato sin enviar los demás (HU-12-C2), impedir los solapes o avisar de ellos al registrar o corregir
(HU-16-C8), filtrar los solapes (HU-16-C9) ni pedir los contratos que terminan antes o después de una sola fecha
(HU-14-C12).

La API no lee ni migra un `empleados.json` ni un `db/empleados.db` anteriores, porque no hay datos antiguos, y no repara
una base de datos dañada: avisa y no la toca (HU-18-C13).

La API no crea el servidor PostgreSQL ni la base de datos: los prepara el humano (HU-18-C8). También quedan fuera los
usuarios y permisos en la API, el pool de conexiones, varios procesos de la API a la vez, las migraciones con Alembic, las
copias de seguridad y el despliegue en un servidor (HU-18).

## 3. Glosario

| Término | Definición |
|---------|------------|
| Empleado | Persona registrada en el directorio, con los campos de la sección 4 |
| Directorio | Conjunto de todos los empleados registrados, activos y de baja |
| Alta | Registro de un empleado nuevo |
| Actualización | Sustitución de los datos de un empleado ya registrado, salvo su `id` (RN-18) |
| Baja | Cambio de `activo` a `false` en un empleado, sin borrarlo (RN-19) |
| Activo | Empleado con `activo=true` |
| De baja | Empleado con `activo=false`; sigue en el directorio |
| Cargo | Puesto del empleado: `desarrollador`, `analista`, `manager` o `soporte` |
| Contrato | Relación laboral de un empleado del directorio, con los campos de la sección 4 |
| Tipo de contrato | `indefinido`, `temporal` o `prácticas`, este último siempre con tilde |
| Hoy | Fecha que devuelve `storage.hoy()` (sección 8): la local del equipo donde se ejecuta la API, en el momento de cada consulta (P-37) |
| Vencido | Contrato con `fecha_fin` anterior a hoy (RN-30) |
| Corrección | Sustitución de los datos de un contrato ya registrado, salvo su `id_contrato` y su `id_empleado` (RN-26) |
| Anulación | Marca que se pone a un contrato registrado por error, sin borrarlo (RN-27) |
| Anulado | Contrato con `anulado=true`, que en la base de datos es la columna `anulado` a verdadero. Con ella a falso no está anulado |
| Solape | Pareja de contratos sin anular del mismo empleado que tienen al menos un día en común (RN-34) |
| Carácter de espaciado | Todo carácter para el que `str.isspace()` de Python es verdadero: espacio, tabulador, salto de línea, retorno de carro, espacio de no separación (U+00A0) y los demás que cumplen esa condición |
| Texto no codificable | Texto que no se puede codificar en UTF-8 porque contiene un sustituto Unicode suelto (U+D800 a U+DFFF), por ejemplo el escape JSON `\ud800`. Una pareja válida, como `\ud83d\ude00`, forma un solo carácter y sí se puede codificar |
| Número no finito | `NaN`, `Infinity`, `-Infinity` o un número que desborda, como `1e999`, escritos sin comillas en el JSON. No son JSON estándar, pero se aceptan al leer el cuerpo de un alta, de una actualización o de un contrato (RN-14, RN-18, RN-23, RN-26). Entre comillas son texto normal |
| Carácter nulo | U+0000, que en JSON se escribe `\u0000`. No es un carácter de espaciado, y PostgreSQL no puede guardarlo |
| Base de datos | La de PostgreSQL que indica `storage.URL_DB`, con las tablas de la sección 4 |
| Fichero de datos | Nombre que conservan las reglas, las decisiones y los CA escritos antes del sprint 7. Significa lo mismo que "base de datos": ya no hay ningún fichero. "El fichero", a secas, también |
| Dañada (o dañado) | Base de datos que se puede leer y tiene alguna de las dos tablas, pero no cumple RN-41 |
| Bloqueada (o bloqueado) | Base de datos cuyas tablas tiene reservadas otro programa, de modo que PostgreSQL no deja leerlas |
| Arrancar | Inicio de la aplicación, antes de atender peticiones |

## 4. Modelo de datos

### Empleado

| Campo | Tipo | Obligatorio | Por defecto | Restricciones | Descripción |
|-------|------|-------------|-------------|---------------|-------------|
| `id` | int | Sí (generado) | — | > 0, único (RN-01) | Identificador |
| `nombre` | str | Sí | — | Al menos un carácter que no sea de espaciado; en el alta y en la actualización se recorta (RN-04); sin texto no codificable (RN-12) ni carácter nulo (RN-47) | Nombre |
| `email` | str | Sí | — | Email válido, único; en el alta y en la actualización se pasa a minúsculas (RN-02) | Correo electrónico |
| `cargo` | enum (str) | Sí | — | Exactamente `desarrollador`, `analista`, `manager` o `soporte` | Puesto |
| `activo` | bool | Sí (generado en el alta; se envía en la actualización) | `true` en el alta (RN-03) | En la actualización, el booleano JSON `true` o `false` (P-29) | Si está activo o de baja |

Un email es válido si lo acepta `EmailStr` de Pydantic, sin más reglas que la de RN-12 y, solo en el alta y en
la actualización, la de seguir siendo válido en minúsculas (RN-02). En las dos se guarda el email que
devuelve `EmailStr`, pasado entero a minúsculas (RN-02, P-09). Al leer el fichero de datos, `EmailStr` solo decide
si el email es válido: se conserva el texto del fichero, no el que devuelve `EmailStr` (RN-36).

### Contrato

Cada contrato pertenece a un solo empleado del directorio, y un empleado puede tener cero, uno o varios.

| Campo | Tipo | Obligatorio | Por defecto | Restricciones | Descripción |
|-------|------|-------------|-------------|---------------|-------------|
| `id_contrato` | int | Sí (generado) | — | > 0, único entre todos los contratos (RN-21) | Identificador |
| `id_empleado` | int | Sí (sale de la ruta) | — | `id` de un empleado del directorio (RN-21) | Empleado al que pertenece |
| `fecha_inicio` | fecha | Sí | — | Fecha que exista, escrita como texto `AAAA-MM-DD` (P-34) | Primer día del contrato |
| `fecha_fin` | fecha o `null` | Solo con `temporal` y `prácticas` (RN-22) | `null` (P-33) | Como `fecha_inicio`, e igual o posterior a ella (RN-22) | Último día del contrato |
| `salario_anual` | float | Sí | — | Número JSON finito, > 0, sin límite de decimales (P-35) | Salario anual |
| `tipo` | enum (str) | Sí | — | Exactamente `indefinido`, `temporal` o `prácticas` | Tipo de contrato |
| `anulado` | bool | No (lo genera la anulación) | Ausente: sin anular | En las respuestas, solo aparece en los anulados y siempre con `true` (RN-27). En la base de datos se guarda siempre, como verdadero o falso (RN-41) | Marca de contrato anulado |

En las respuestas, las fechas se escriben también como texto `AAAA-MM-DD`; en la base de datos son `DATE`. Las respuestas
llevan siempre `fecha_fin`, con `null` si no tiene valor, que en la base de datos es `NULL` (RN-41).

### Tablas de la base de datos

La base de datos tiene dos tablas, `empleados` y `contratos`. Sus columnas se llaman como los campos (RN-41, P-57):

| Tabla | Columna | Tipo de PostgreSQL | Admite `NULL` |
|-------|---------|--------------------|---------------|
| `empleados` | `id` | `BIGINT` | No |
| `empleados` | `nombre` | `TEXT` | No |
| `empleados` | `email` | `TEXT` | No |
| `empleados` | `cargo` | `TEXT` | No |
| `empleados` | `activo` | `BOOLEAN`: verdadero si está activo, falso si está de baja | No |
| `contratos` | `id_contrato` | `BIGINT` | No |
| `contratos` | `id_empleado` | `BIGINT` | No |
| `contratos` | `fecha_inicio` | `DATE` | No |
| `contratos` | `fecha_fin` | `DATE` | Sí: sin fecha de fin |
| `contratos` | `salario_anual` | `DOUBLE PRECISION` | No |
| `contratos` | `tipo` | `TEXT` | No |
| `contratos` | `anulado` | `BOOLEAN`: verdadero si está anulado, falso si no | No |

Los ids los calcula la API (RN-01, RN-21): las columnas no son `SERIAL` ni `IDENTITY`. `email` no lleva `UNIQUE`, porque se
admiten repetidos ya guardados (HU-17-C11); el alta y la actualización los siguen rechazando (RN-02).

En las tablas que crea la API, `id` e `id_contrato` son la clave primaria de su tabla, e `id_empleado` es una clave ajena que
referencia a `empleados (id)`, como hasta ahora. Unas tablas ya creadas sin esas restricciones también valen: al arrancar solo
se comprueban las columnas y los datos (RN-41).

### Solape

No se guarda: se calcula en cada consulta con los contratos que hay en ese momento (RN-34).

| Campo | Tipo | Obligatorio | Por defecto | Restricciones | Descripción |
|-------|------|-------------|-------------|---------------|-------------|
| `id_empleado` | int | Sí (generado) | — | `id` de un empleado del directorio | Empleado de los dos contratos |
| `id_contrato_menor` | int | Sí (generado) | — | Menor que `id_contrato_mayor` | Contrato de la pareja con el `id_contrato` más bajo |
| `id_contrato_mayor` | int | Sí (generado) | — | — | El otro contrato de la pareja |
| `primer_dia` | fecha | Sí (generado) | — | Texto `AAAA-MM-DD` | Primer día en común |
| `ultimo_dia` | fecha o `null` | Sí (generado) | — | Texto `AAAA-MM-DD`; `null` si ninguno de los dos contratos tiene `fecha_fin` | Último día en común |

### Esquemas de la API

| Esquema | Uso | Campos |
|---------|-----|--------|
| `EmpleadoCrear` | Entrada en `POST /empleados` | `nombre`, `email`, `cargo` (todos obligatorios) |
| `EmpleadoActualizar` | Entrada en `PUT /empleados/{id}` | `nombre`, `email`, `cargo`, `activo` (todos obligatorios) |
| `Empleado` | Salida | `id`, `nombre`, `email`, `cargo`, `activo` |
| `ContratoCrear` | Entrada en `POST /empleados/{id}/contratos` y en `PUT /contratos/{id_contrato}` | `fecha_inicio`, `salario_anual`, `tipo` (obligatorios) y `fecha_fin` (según `tipo`) |
| `Contrato` | Salida | `id_contrato`, `id_empleado`, `fecha_inicio`, `fecha_fin`, `salario_anual`, `tipo` (siempre los seis) y, solo si está anulado, `anulado` |
| `Solape` | Salida | `id_empleado`, `id_contrato_menor`, `id_contrato_mayor`, `primer_dia`, `ultimo_dia` (siempre los cinco) |

## 5. Contrato de la API

**Error común a todas las rutas:** cualquier petición, también una consulta, responde 500, con el cuerpo que da FastAPI por
defecto (P-11), si no puede leer en la base de datos los que necesita o si no son válidos (RN-45). Vale aunque la tabla de
errores de la ruta no lo repita. Un 400 o un 422 prevalecen sobre este 500, porque no necesitan los datos; este 500 prevalece
sobre el 404 y el 409 que se deciden con esos datos. Si se pueden leer y lo que falla es la escritura, prevalecen el 404 y el
409 (P-51).

**Datos que necesita cada petición** (P-54):

| Petición | Datos que necesita |
|----------|--------------------|
| `GET /empleados` | Las filas de todos los empleados, también las que los filtros dejan fuera |
| `POST /empleados` | El `id` y el `email` de todos los empleados |
| `GET` y `DELETE /empleados/{id}` | La fila de ese empleado |
| `PUT /empleados/{id}` | La fila de ese empleado y, si existe, el `id` y el `email` de todos los demás |
| `POST /empleados/{id}/contratos` | La fila de ese empleado y, si existe y está activo, el `id_contrato` de todos los contratos |
| `GET /empleados/{id}/contratos` | La fila de ese empleado y, si existe, las de todos sus contratos, también las que los filtros dejan fuera |
| `GET /contratos` y `GET /contratos/solapados` | Las filas de todos los contratos, también las que no aparecen en la respuesta |
| `GET`, `PUT` y `DELETE /contratos/{id_contrato}` | La fila de ese contrato |

Una fila es válida si todas sus columnas cumplen RN-41, sin compararla con otras filas (P-55). Cuando solo se necesitan el
`id`, el `email` o el `id_contrato` de las demás filas, basta con que tengan el tipo de la sección 4: entero o texto.

### 5.1 `POST /empleados` — Dar de alta a un empleado

- **Entrada:** `EmpleadoCrear`. Los demás campos se ignoran (RN-05).
- **Respuesta OK:** `201 Created` → `Empleado`, con el `email` en minúsculas (RN-02) y el `nombre` sin
  espaciado al principio ni al final (RN-04), tal como se guardan.
- **Errores** (P-01); si se dan a la vez las condiciones del 422 y del 409, se responde 422, y las del 400
  prevalecen sobre todas las demás, porque el cuerpo no se llega a validar:

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 400 | El cuerpo llega con un `Content-Type` JSON, pero FastAPI no puede decodificarlo, por ejemplo `{"nombre":"\xff"}`, donde `\xff` es un solo byte (RN-14, P-16), o no puede leerlo porque supera un límite de lectura, por ejemplo con demasiados niveles o con un entero de demasiadas cifras en cualquier campo, también en los que se ignoran (RN-15, P-17, P-18) | `{"detail": "There was an error parsing the body"}`, el que da FastAPI |
  | 422 | Falta un campo obligatorio, su valor no cumple la sección 4 o el cuerpo no es un objeto JSON enviado con un `Content-Type` JSON (RN-14) | Formato estándar de FastAPI; si ese cuerpo no se puede enviar, la forma reducida de abajo |
  | 409 | Ya hay un empleado con ese email (RN-02) | `{"detail": "Ya existe un empleado con ese email"}` |
  | 500 | No se puede guardar en la base de datos (RN-44), también si es porque el `id` siguiente supera un límite de escritura (P-58) | El que da FastAPI por defecto, sin mensaje propio (P-11) |

- **Forma reducida del 422** (P-15): el formato estándar incluye los datos recibidos (`input`), y hay
  datos que no se pueden enviar en una respuesta JSON en UTF-8: texto no codificable, números no finitos
  y bytes que no son UTF-8. Si el cuerpo estándar no se puede enviar, por estos datos o por cualquier otro
  motivo, cada elemento de `detail` tiene exactamente `loc`, `msg` y `type`, sin `input` ni ningún otro
  campo, y ninguno de los tres contiene esos datos. En los demás casos, el 422 no cambia.

### 5.2 `GET /empleados/{id}` — Consultar un empleado

- **Entrada:** `id` (int) en la ruta. Formas como `01`, `+1` o `1.0` equivalen al entero 1 (P-12).
- **Respuesta OK:** `200 OK` → `Empleado`, esté activo o de baja.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 404 | No hay ningún empleado con ese `id` | `{"detail": "Empleado no encontrado"}` (P-01) |
  | 422 | El `id` no es un número entero (P-05, P-12), o lo es pero supera un límite de lectura, en lugar del 404 (RN-15, P-21) | Formato estándar de FastAPI |

### 5.3 `GET /empleados` — Listar los empleados

- **Entrada:** tres filtros opcionales en la consulta (query params). Con cualquier otro parámetro, la consulta
  se rechaza (RN-32, P-26).

  | Parámetro | Tipo | Obligatorio | Por defecto | Restricciones |
  |-----------|------|-------------|-------------|---------------|
  | `cargo` | enum (str) | No | Sin filtro | Exactamente `desarrollador`, `analista`, `manager` o `soporte` |
  | `activo` | bool | No | Sin filtro | `true` o `false`, o una de las formas equivalentes de P-25 |
  | `nombre` | str | No | Sin filtro | Parte del nombre que se busca, con algo más que espaciado y signos sueltos (RN-33) |

- **Respuesta OK:** `200 OK` → lista JSON de `Empleado`, ordenada por `id` de menor a mayor (RN-16). Si no
  hay ninguno que mostrar, `[]`.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 422 | `cargo`, `activo` o `nombre` tienen un valor no admitido (RN-32, RN-33), también si está vacío (P-23) | Formato estándar de FastAPI (P-01), con `loc` `["query", "<filtro>"]` |
  | 422 | La consulta lleva un parámetro distinto de `cargo`, `activo` y `nombre` (RN-32, P-26) | Formato estándar de FastAPI (P-01), con `loc` `["query", "<parámetro>"]` |

### 5.4 `PUT /empleados/{id}` — Actualizar un empleado

- **Entrada:** `id` (int) en la ruta, como en la sección 5.2, y `EmpleadoActualizar` en el cuerpo. Los demás
  campos del cuerpo, también `id`, se ignoran (RN-05).
- **Respuesta OK:** `200 OK` → `Empleado` con los datos nuevos, tal como se guardan (P-27).
- **Errores** (P-01); si se dan a la vez las condiciones de varios, se responde el primero de la tabla (P-28):

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 400 | FastAPI no puede decodificar o leer el cuerpo, en los mismos casos que en la sección 5.1 | `{"detail": "There was an error parsing the body"}` |
  | 422 | El `id` de la ruta no es válido, como en la sección 5.2, falta un campo obligatorio, su valor no cumple la sección 4 o el cuerpo no es un objeto JSON enviado con un `Content-Type` JSON (RN-14) | Formato estándar de FastAPI o, si no se puede enviar, la forma reducida de la sección 5.1 (P-15) |
  | 404 | No hay ningún empleado con ese `id` | `{"detail": "Empleado no encontrado"}` |
  | 409 | Otro empleado ya tiene ese email (RN-02) | `{"detail": "Ya existe un empleado con ese email"}` |
  | 500 | No se puede guardar en la base de datos (RN-44) | El que da FastAPI por defecto (P-11) |

### 5.5 `DELETE /empleados/{id}` — Dar de baja a un empleado

- **Entrada:** `id` (int) en la ruta, como en la sección 5.2. Sin cuerpo.
- **Respuesta OK:** `200 OK` → `Empleado` con `activo=false` (P-27), también si ya estaba de baja.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 422 | El `id` de la ruta no es válido, como en la sección 5.2 | Formato estándar de FastAPI |
  | 404 | No hay ningún empleado con ese `id` | `{"detail": "Empleado no encontrado"}` (P-01) |
  | 500 | No se puede guardar en la base de datos (RN-44) | El que da FastAPI por defecto (P-11) |

### 5.6 `POST /empleados/{id}/contratos` — Registrar un contrato

- **Entrada:** `id` (int) del empleado en la ruta, como en la sección 5.2, y `ContratoCrear` en el cuerpo. Los
  demás campos del cuerpo, también `id_contrato`, `id_empleado` y `anulado`, se ignoran (RN-23).
- **Respuesta OK:** `201 Created` → `Contrato`, tal como se guarda (P-31).
- **Errores**; si se dan a la vez las condiciones de varios, se responde el primero de la tabla (P-32):

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 400 | FastAPI no puede decodificar o leer el cuerpo, en los mismos casos que en la sección 5.1 | `{"detail": "There was an error parsing the body"}` |
  | 422 | El `id` de la ruta no es válido, como en la sección 5.2, los datos no cumplen RN-22 o el cuerpo no es un objeto JSON enviado con un `Content-Type` JSON (RN-14) | Formato estándar de FastAPI o, si no se puede enviar, la forma reducida de la sección 5.1 (P-15). El `loc` de cada dato no válido es `["body", "<campo>"]` (RN-22) |
  | 404 | No hay ningún empleado con ese `id` | `{"detail": "Empleado no encontrado"}` (P-31) |
  | 409 | El empleado está de baja (RN-23) | `{"detail": "El empleado está de baja"}` (P-31) |
  | 500 | No se puede guardar en la base de datos (RN-44) | El que da FastAPI por defecto (P-11) |

### 5.7 `GET /empleados/{id}/contratos` — Listar los contratos de un empleado

- **Entrada:** `id` (int) del empleado en la ruta, como en la sección 5.2, y dos filtros opcionales en la consulta.
  Con cualquier otro parámetro, la consulta se rechaza (RN-29).

  | Parámetro | Tipo | Obligatorio | Por defecto | Restricciones |
  |-----------|------|-------------|-------------|---------------|
  | `vencidos` | bool | No | Sin filtro | `true` o `false`, o una de las formas equivalentes de P-25 (P-39) |
  | `anulados` | bool | No | `false`: solo los no anulados | `true` o `false`, o una de las formas equivalentes de P-25 (P-39) |

- **Respuesta OK:** `200 OK` → lista JSON de `Contrato`, ordenada por `id_contrato` de menor a mayor (RN-29),
  esté el empleado activo o de baja. Si no hay ninguno que mostrar, `[]`.
- **Errores**; si se dan a la vez las condiciones de los dos, se responde 422 (P-36):

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 422 | El `id` de la ruta no es válido, como en la sección 5.2, `vencidos` o `anulados` tienen un valor no admitido o vacío (P-39), o la consulta lleva otro parámetro (RN-29) | Formato estándar de FastAPI, con `loc` `["query", "<parámetro>"]` si el error está en la consulta |
  | 404 | No hay ningún empleado con ese `id` | `{"detail": "Empleado no encontrado"}` (P-01) |

### 5.8 `GET /contratos/{id_contrato}` — Consultar un contrato

- **Entrada:** `id_contrato` (int) en la ruta. Se lee igual que el `id` de un empleado (sección 5.2): `01`, `+1` o
  `1.0` equivalen al entero 1 (P-12). Los parámetros de la consulta se ignoran (P-40).
- **Respuesta OK:** `200 OK` → `Contrato`, esté anulado o no y esté su empleado activo o de baja.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 422 | El `id_contrato` no es un número entero (P-05, P-12), o lo es pero supera un límite de lectura (RN-15, P-21) | Formato estándar de FastAPI, con `loc` `["path", "id_contrato"]` |
  | 404 | No hay ningún contrato con ese `id_contrato` | `{"detail": "Contrato no encontrado"}` (P-41) |

### 5.9 `PUT /contratos/{id_contrato}` — Corregir un contrato

- **Entrada:** `id_contrato` (int) en la ruta, como en la sección 5.8, y `ContratoCrear` en el cuerpo. Los demás campos
  del cuerpo, también `id_contrato`, `id_empleado` y `anulado`, se ignoran (RN-26).
- **Respuesta OK:** `200 OK` → `Contrato` con los datos nuevos, tal como se guardan (P-41).
- **Errores**; si se dan a la vez las condiciones de varios, se responde el primero de la tabla (P-41):

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 400 | FastAPI no puede decodificar o leer el cuerpo, en los mismos casos que en la sección 5.1 | `{"detail": "There was an error parsing the body"}` |
  | 422 | El `id_contrato` de la ruta no es válido, como en la sección 5.8, los datos no cumplen RN-22 o el cuerpo no es un objeto JSON enviado con un `Content-Type` JSON (RN-14) | Formato estándar de FastAPI o, si no se puede enviar, la forma reducida de la sección 5.1 (P-15). El `loc` de cada dato no válido es `["body", "<campo>"]` (RN-22) |
  | 404 | No hay ningún contrato con ese `id_contrato` | `{"detail": "Contrato no encontrado"}` |
  | 409 | El contrato está anulado (RN-26) | `{"detail": "El contrato está anulado"}` |
  | 500 | No se puede guardar en la base de datos (RN-44) | El que da FastAPI por defecto (P-11) |

### 5.10 `DELETE /contratos/{id_contrato}` — Anular un contrato

- **Entrada:** `id_contrato` (int) en la ruta, como en la sección 5.8. Sin cuerpo.
- **Respuesta OK:** `200 OK` → `Contrato` con `anulado=true` (P-41), también si ya estaba anulado.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 422 | El `id_contrato` de la ruta no es válido, como en la sección 5.8 | Formato estándar de FastAPI |
  | 404 | No hay ningún contrato con ese `id_contrato` | `{"detail": "Contrato no encontrado"}` (P-41) |
  | 500 | No se puede guardar en la base de datos (RN-44) | El que da FastAPI por defecto (P-11) |

### 5.11 `GET /contratos` — Listar los contratos que terminan entre dos fechas

- **Entrada:** dos fechas obligatorias y un filtro opcional en la consulta. Con cualquier otro parámetro, también
  `vencidos`, la consulta se rechaza (RN-31).

  | Parámetro | Tipo | Obligatorio | Por defecto | Restricciones |
  |-----------|------|-------------|-------------|---------------|
  | `fin_desde` | fecha | Sí | — | Fecha que exista, con la forma exacta `AAAA-MM-DD` (P-34) |
  | `fin_hasta` | fecha | Sí | — | Como `fin_desde`, e igual o posterior a ella (P-43) |
  | `anulados` | bool | No | `false`: solo los no anulados | `true` o `false`, o una de las formas equivalentes de P-25 (P-39) |

- **Respuesta OK:** `200 OK` → lista JSON de `Contrato`, ordenada por `id_contrato` de menor a mayor (RN-31). Si no hay
  ninguno que mostrar, `[]`.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 422 | Falta una fecha, está vacía o no es válida, `fin_desde` es posterior a `fin_hasta`, `anulados` tiene un valor no admitido o vacío, o la consulta lleva otro parámetro (RN-31) | Formato estándar de FastAPI, con un elemento por cada dato no válido y `loc` `["query", "<parámetro>"]`. Si `fin_desde` es posterior a `fin_hasta`, `["query", "fin_hasta"]` (P-43) |

### 5.12 `GET /contratos/solapados` — Listar los contratos solapados

- **Entrada:** ninguna. Con cualquier parámetro en la consulta, se rechaza (RN-34).
- **Ruta fija:** `solapados` no es un `id_contrato`: esta ruta DEBE responder a la consulta de solapes, no el 422 de la
  sección 5.8.
- **Respuesta OK:** `200 OK` → lista JSON de `Solape`, uno por pareja de contratos, en el orden de RN-34. Si no hay
  ninguno, `[]`.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 422 | La consulta lleva algún parámetro (RN-34) | Formato estándar de FastAPI, con `loc` `["query", "<parámetro>"]` |

## 6. Reglas de negocio

- **RN-01 (id):** el sistema asigna como `id` el mayor `id` del directorio más 1, contando a los
  empleados de baja, o 1 si el directorio está vacío. Un `id` nunca se reutiliza. Si ese `id` no se puede
  escribir por un límite, el alta falla al guardar (RN-44, P-58).
- **RN-02 (email único):** no puede haber dos empleados con el mismo email, sin distinguir mayúsculas
  y minúsculas, aunque uno esté de baja. Al actualizar un empleado, su propio email no cuenta como
  repetido, pero el de cualquier otro sí (P-30). En el alta y en la actualización, el email se pasa entero a
  minúsculas, y así se guarda y se devuelve (P-02). Si al pasarlo a minúsculas deja de ser válido, se rechaza
  con 422 y no se guarda nada (RN-06, RN-18): algunas letras, como `İ` (U+0130), ocupan más bytes en
  minúscula, y el email puede superar así los 254 bytes en UTF-8 que admite `EmailStr`. De los emails guardados en el fichero se
  compara el texto tal cual está guardado, sin distinguir mayúsculas y minúsculas (P-14). "Pasar a
  minúsculas" y "sin distinguir mayúsculas y minúsculas" significan siempre aplicar `str.lower()` de
  Python: dos emails son el mismo si, tras aplicárselo a los dos, los textos son idénticos, sin ninguna
  otra equivalencia de Unicode (P-20). Por eso `ΟΔΟΣ@empresa.com`, que se guarda como
  `οδος@empresa.com`, con sigma final, y `οδοσ@empresa.com` son emails distintos.
- **RN-03 (activo en el alta):** todo empleado queda con `activo=true` al darlo de alta.
- **RN-04 (nombre):** en el alta y en la actualización se quitan todos los caracteres de espaciado del
  principio y del final del nombre, y así se guarda y se devuelve; los interiores no cambian (P-03). El
  nombre DEBE tener al menos un carácter que no sea de espaciado: si al quitarlos queda vacío, la petición se
  rechaza. *Precisada por RN-47 (sprint 7): también se rechaza si contiene el carácter nulo.*
- **RN-05 (datos ignorados):** si el alta incluye `id` o `activo`, se ignoran, tengan el valor que
  tengan, y el alta no se rechaza. Cualquier otro campo desconocido también se ignora (P-04). En la
  actualización se ignoran igual el `id` y los campos desconocidos, pero no `activo` (RN-18). La única
  excepción es un valor que impide leer el cuerpo entero (RN-15).
- **RN-06 (alta rechazada):** un alta rechazada no guarda nada: `GET /empleados/{id}` con el `id` que
  le habría tocado devuelve 404 con `{"detail": "Empleado no encontrado"}`, o 422 si ese `id` supera un
  límite de lectura (P-21), y el fichero de datos queda como estaba.
- **RN-07 (formato del fichero de datos):** *Sustituida por RN-20 (sprint 4).* JSON en UTF-8 con un objeto que tiene dos listas,
  `empleados` y `contratos`. Cada elemento de `empleados` tiene los cinco campos de `Empleado`, todos
  obligatorios y con las restricciones de la sección 4, salvo la unicidad del `email`: no se comprueba al
  cargar, y un fichero con emails repetidos cumple el formato (P-07). Un `email` con mayúsculas o un
  `nombre` con espaciado al principio o al final también cumplen el formato (P-08). Un fichero con
  campos desconocidos también lo cumple, pero esos campos se pierden en el siguiente guardado (P-13); PUEDEN
  contener números no finitos, aunque no sean JSON estándar (P-19). No lo
  cumple un fichero con texto no codificable en cualquier parte, también en un campo desconocido, ni uno
  que no se puede leer por un límite, aunque la causa esté en un campo desconocido (RN-15). En
  esta versión `contratos` está vacía y se mantiene en el fichero al guardar.
- **RN-08 (guardado):** cada alta, actualización, baja o registro, corrección o anulación de contrato que se acepta se
  guarda en el fichero de datos antes de responder. Cada guardado conserva todos los empleados y contratos que la
  petición no cambia, también los contratos anulados, con su marca.
- **RN-09 (carga):** *Sustituida por RN-36 (sprint 6).* Al arrancar, el directorio pasa a contener exactamente los empleados y los contratos del
  fichero de datos, con los mismos valores: ni el `email` se pasa a minúsculas ni el `nombre` se recorta (P-08).
- **RN-10 (fichero inexistente):** *Sustituida por RN-37 (sprint 6).* Si el fichero de datos no existe, la API arranca con el directorio
  vacío. El fichero se crea en la primera alta aceptada (P-06).
- **RN-11 (fichero dañado):** *Sustituida por RN-38 (sprint 6).* Si el fichero de datos no es un JSON válido o no cumple RN-28, incluidos
  dos empleados con el mismo `id`, la API no arranca, avisa con un error que indica la ruta del
  fichero y no lo modifica (P-07). Un número no finito no hace por sí solo que el JSON deje de ser
  válido: en un campo desconocido se acepta (RN-28, P-19), y en uno de `Empleado` o de `Contrato` incumple la
  sección 4.
- **RN-12 (texto no codificable):** si el `nombre`, el `email` o el `cargo` de un alta contienen texto no
  codificable, el alta se rechaza con 422 (P-15) y no guarda nada (RN-06). Se comprueba el texto tal como
  se recibe, antes de cualquier transformación: `"\"Eva \ud800\" <eva@empresa.com>"`, con el nombre entre
  comillas, también se rechaza como `email`, aunque `EmailStr` lo acepte y descarte el nombre (P-09). En
  los datos que se ignoran (RN-05), ese texto también se ignora y no provoca por sí solo el rechazo.
- **RN-13 (guardado seguro):** *Sustituida por RN-39 (sprint 6).* Si un guardado falla con un error, el fichero de datos conserva completo el
  contenido anterior o, si no existía, sigue sin existir. Si el proceso termina de repente durante un
  guardado, el fichero contiene completo el contenido anterior o el nuevo, nunca queda vacío ni a medias;
  si no existía, sigue sin existir o contiene completo el nuevo. El corte de luz queda fuera de alcance.
  Un alta cuyo guardado falla no se acepta: el empleado tampoco queda en el directorio en memoria
  y su `id` sigue libre para la siguiente alta. Una actualización o una baja cuyo guardado falla tampoco se
  acepta: el empleado queda como estaba, también en el directorio en memoria. Un contrato cuyo guardado falla
  tampoco queda registrado en memoria, y su `id_contrato` sigue libre para el siguiente. Una corrección o una anulación
  cuyo guardado falla tampoco se acepta: el contrato queda como estaba, también en memoria. Si el guardado usa un
  fichero temporal, DEBE borrarlo cuando falla con un error; solo puede quedar si el proceso se interrumpe, y uno abandonado no impide
  los guardados siguientes. Todo esto vale también si el guardado falla porque el `id` o el `id_contrato`
  siguiente supera un límite de escritura (P-22).
- **RN-14 (números no finitos y cuerpos que no son JSON):** si el `nombre`, el `email` o el `cargo` de un
  alta son un número no finito o una lista u objeto que lo contiene, o si el cuerpo entero es un número no
  finito o una lista que lo contiene, el alta se rechaza con 422 (P-15). En los datos que se ignoran
  (RN-05), ese número también se ignora y no provoca por sí solo el rechazo. Un alta sin `Content-Type`
  JSON se rechaza con 422, sean o no UTF-8 sus bytes (P-15). Con `Content-Type` JSON se deja lo que hace
  FastAPI (P-16): si no puede decodificar el cuerpo, 400; si lo decodifica pero no es JSON, 422; si lo
  decodifica y es JSON, aunque esté en UTF-16 o UTF-32, se valida como cualquier otra alta, salvo que supere
  un límite de lectura (RN-15). En todos los casos de rechazo no se guarda nada (RN-06).
- **RN-15 (límites de lectura):** si Python, FastAPI o Pydantic no pueden leer el cuerpo de un alta, de una
  actualización o de un contrato, o el `id` o el `id_contrato` de la ruta, por sus propios límites, por
  ejemplo el de niveles anidados o el de cifras de un entero, se rechaza entero con el error que se indica aquí (P-18,
  P-21). Esta regla prevalece sobre las que mandan ignorar datos (RN-05, RN-14, RN-23, RN-26).
  - **En el alta, en la actualización y en el registro y la corrección de un contrato, con `Content-Type` JSON:** si
    FastAPI no puede leer el cuerpo por un límite, se responde 400 con
    `{"detail": "There was an error parsing the body"}` y no se guarda nada (RN-06, RN-18, RN-23, RN-26), sea cual sea el
    campo que lo causa. Sin `Content-Type` JSON no se intenta leer y se aplica RN-14 (422).
  - **Al consultar, actualizar o dar de baja a un empleado, al registrar o listar sus contratos y al consultar, corregir
    o anular un contrato:** si el `id` o el `id_contrato` de la ruta es un entero que no se puede leer por un límite, se
    responde 422 con el formato estándar de FastAPI, no 404 (P-21).
  - **Al cargar el fichero de datos:** *Sustituido por RN-35 y RN-38 (sprint 6), hoy RN-41 y RN-43.* Si no se puede leer por un límite, está
    dañado y se aplica RN-11: la API no arranca, avisa con el error de P-07 y no modifica el fichero.
  - **Id que no cabe en la base de datos:** un `id` o un `id_contrato` de la ruta que sí se puede leer, pero es mayor o
    menor que los enteros que admite un `BIGINT`, es un id que no existe: 404, no 500 (HU-17-C2, HU-18-C2).
  - **Cuándo no se aplica:** si el cuerpo o el `id` sí se puede leer, valen las demás reglas sin
    excepción: lo que se ignora se ignora, un valor no válido da 422 y un `id` que no existe da 404.
  - **Qué no justifica:** solo permite los tres resultados anteriores. Un 500, un 422 que no se puede enviar
    (P-15), un alta, una actualización, un contrato o una corrección rechazados que guardan algo (RN-06, RN-18, RN-23,
    RN-26) o un
    dato guardado modificado o perdido (RN-43, RN-44) incumplen la spec, aunque los cause un límite.
  - **Única excepción al 500:** un alta válida da 500 si el `id` que le toca (RN-01) no se puede escribir en
    la base de datos por un límite, y un contrato válido, si no se puede escribir su `id_contrato` (RN-21). Es un
    fallo al guardar, con todas las garantías de RN-44 (P-58). Solo ocurre si los datos se editaron a mano para
    poner un `id` o un `id_contrato` en ese límite; ningún otro 500 causado por un límite se admite, salvo el de un
    texto que supera el tamaño máximo de PostgreSQL (P-58).
  - **Valores de los límites de lectura:** dependen de la versión de Python y de Pydantic y no son contrato. Como
    ejemplo, hoy un entero de más de 4300 cifras no se puede leer ni en el alta ni en la ruta de una consulta.
- **RN-16 (listado):** sin filtros, el listado contiene a todos los empleados del directorio, activos y de
  baja. Con filtros o sin ellos, sale ordenado por `id`, de menor a mayor, sea cual sea el orden en que
  estén guardados.
- **RN-17 (filtros del listado):** *Sustituida por RN-32 (sprint 5).* Con `cargo`, el listado contiene solo a los empleados con ese cargo,
  activos y de baja; con `activo`, solo a los activos (`true`) o solo a los de baja (`false`); con los dos,
  solo a los que cumplen ambos. Que ninguno los cumpla no es un error. Si el valor de algún filtro no es
  válido, la consulta entera se rechaza con 422, aunque el otro filtro sea correcto. También se rechaza
  entera con 422 si lleva un parámetro distinto de `cargo` y `activo`, aunque los filtros sean correctos
  (P-26). Si un filtro se repite, solo cuenta su último valor (P-24).
- **RN-18 (actualización):** el `nombre`, el `email`, el `cargo` y el `activo` del empleado pasan a ser los
  enviados. Los cuatro son obligatorios, aunque no cambien, y el `id` nunca cambia. Con `activo` se PUEDE dar
  de baja a un empleado o volver a activarlo. Lo que RN-12, RN-14 y RN-15 dicen del cuerpo de un alta vale
  también para el de una actualización, y lo que RN-12 y RN-14 dicen del `nombre`, el `email` y el `cargo`
  vale además para `activo`. Una actualización rechazada no cambia nada: no se crea ningún empleado, todos
  quedan como estaban y el fichero de datos, también.
- **RN-19 (baja):** el empleado pasa a tener `activo=false` y sigue en el directorio. Los demás campos se
  conservan tal cual, sin normalizar un `email` o un `nombre` que venga así del fichero (P-08). Dar de baja a
  quien ya lo está se acepta y lo deja de baja. Si el empleado no existe, no cambia nada.
- **RN-20 (formato del fichero de datos, con contratos):** *Sustituida por RN-28 (sprint 5).* Sustituye a RN-07, que exigía
  la lista de contratos vacía. El fichero es un JSON en UTF-8 con un objeto que tiene dos listas, `empleados` y `contratos`, las dos
  obligatorias; cualquiera de ellas PUEDE estar vacía. Un fichero guardado antes de que existieran los contratos
  tiene `contratos` vacía: cumple el formato y se carga sin migración (HU-08-C8).
  - **Empleados:** no cambia nada respecto a RN-07. Cada elemento tiene los cinco campos de `Empleado`, todos
    obligatorios y con las restricciones de la sección 4, salvo la unicidad del `email`, que no se comprueba al
    cargar (P-07). Un `email` con mayúsculas o un `nombre` con espaciado al principio o al final cumplen el
    formato (P-08).
  - **Contratos:** cada elemento tiene los campos de `Contrato`, todos obligatorios salvo `fecha_fin`: si falta,
    equivale a `null`, igual que al registrar, así que vale con `indefinido`, y con `temporal` o `prácticas` el
    fichero no cumple el formato. Al guardar, la API escribe siempre los seis campos, con `fecha_fin` a `null` si no
    tiene valor. Los datos cumplen RN-22, el `id_contrato` es mayor que 0 y no se repite, y el `id_empleado` es el de
    un empleado de la lista `empleados`, activo o de baja (P-38).
  - **Campos desconocidos:** se admiten, pero se pierden en el siguiente guardado (P-13). PUEDEN contener números
    no finitos, aunque no sean JSON estándar (P-19).
  - **No cumple el formato** un fichero con texto no codificable en cualquier parte, también en un campo
    desconocido, ni uno que no se puede leer por un límite, aunque la causa esté en un campo desconocido (RN-15).
- **RN-21 (id_contrato e id_empleado):** el sistema asigna como `id_contrato` el mayor `id_contrato` de todos
  los contratos, sean del empleado que sean y estén anulados o no, más 1, o 1 si no hay ninguno. Nunca se reutiliza. El
  `id_empleado` es siempre el `id` de la ruta en la que se registra. Ninguno de los dos cambia después (RN-26).
- **RN-22 (datos válidos de un contrato):** vale al registrar, al corregir y para los contratos del fichero de datos (RN-41). `fecha_inicio`, `salario_anual` y `tipo` son obligatorios.
  `fecha_fin` es obligatoria con `temporal` y `prácticas`, y opcional con `indefinido`; enviarla con `null`
  equivale a no enviarla (P-33). Si tiene valor, DEBE ser igual o posterior a `fecha_inicio`, sea cual sea el
  `tipo`. Las formas admitidas de las fechas y del salario están en P-34 y P-35.
  - **`loc` del error:** es siempre el del campo. Si falta una `fecha_fin` obligatoria o es anterior a
    `fecha_inicio`, es `["body", "fecha_fin"]`, no `["body"]`.
  - **Comprobaciones entre campos:** solo se hacen si los campos de los que dependen son válidos. Por ejemplo, si
    `tipo` no es válido y falta `fecha_fin`, solo se avisa de `tipo`.
- **RN-23 (registro de un contrato):** solo se registran contratos de empleados activos. Un empleado PUEDE tener
  varios, también con fechas solapadas. Si el cuerpo incluye `id_contrato`, `id_empleado`, `anulado` o un campo
  desconocido, se ignoran, tengan el valor que tengan, y el registro no se rechaza: el contrato queda sin anular. Lo que RN-12, RN-14 y RN-15 dicen del
  cuerpo de un alta vale también para el de un contrato, y lo que RN-12 y RN-14 dicen del `nombre`, el `email` y
  el `cargo`, para los cuatro campos de `ContratoCrear`. Un registro rechazado no guarda nada: el fichero de datos
  queda como estaba.
- **RN-24 (listado de contratos):** *Sustituida por RN-29 (sprint 5).* Contiene solo los contratos del empleado de la ruta, activo o de baja, y sale
  ordenado por `id_contrato`, de menor a mayor, con filtro o sin él y sea cual sea el orden en que estén
  guardados. Sin filtro, están todos. Que no haya ninguno no es un error. Si la consulta lleva un parámetro
  distinto de `vencidos`, se rechaza entera con 422, aunque el filtro sea correcto.
- **RN-25 (vencidos):** *Sustituida por RN-30 (sprint 5).* Un contrato está vencido solo si su `fecha_fin` es anterior a hoy; el que termina hoy no
  lo está, y el que no tiene `fecha_fin` no lo está nunca. Con `vencidos=true`, el listado contiene solo los
  vencidos; con `vencidos=false`, solo los que no lo están.
- **RN-26 (corrección de un contrato):** la `fecha_inicio`, la `fecha_fin`, el `salario_anual` y el `tipo` del contrato
  pasan a ser los enviados, que cumplen RN-22. Hay que enviarlos todos, aunque no cambien; con `indefinido`, una
  `fecha_fin` ausente o `null` deja el contrato sin fecha de fin, aunque antes la tuviera. El `id_contrato` y el
  `id_empleado` nunca cambian.
  - **Empleado:** da igual que esté activo o de baja, y no cambia. El contrato PUEDE quedar solapado con otro.
  - **Contrato anulado:** no se puede corregir (P-41). Corregir tampoco sirve para anular ni para deshacer una anulación.
  - **Datos ignorados:** si el cuerpo incluye `id_contrato`, `id_empleado`, `anulado` o un campo desconocido, se ignoran,
    tengan el valor que tengan, y no provocan por sí solos el rechazo.
  - **Datos que no se pueden leer o enviar:** lo que RN-23 dice de RN-12, RN-14 y RN-15 para el cuerpo de un registro vale
    también para el de una corrección.
  - **Corrección rechazada:** no cambia nada. No se crea ningún contrato, y todos quedan como estaban en el fichero
    de datos.
- **RN-27 (anulación de un contrato):** el contrato pasa a estar anulado y sigue guardado, con todos sus datos y su
  `id_contrato`, que no se reutiliza (RN-21). Da igual que su empleado esté activo o de baja, y el empleado no cambia.
  Anular un contrato ya anulado se acepta y lo deja anulado. Si el contrato no existe, no cambia nada. No se puede deshacer.
  - **Marca:** un contrato anulado tiene además `anulado=true` en todas las respuestas. Los que no lo están tienen
    exactamente los otros seis campos, sin `anulado`, en todas las respuestas. En la base de datos, la columna `anulado`
    es verdadera en los anulados y falsa en los demás (RN-41).
- **RN-28 (formato del fichero de datos, con contratos anulados):** *Sustituida por RN-35 (sprint 6).* Sustituye a RN-20, que no preveía la marca de anulado. El
  fichero es un JSON en UTF-8 con un objeto que tiene dos listas, `empleados` y `contratos`, las dos obligatorias;
  cualquiera de ellas PUEDE estar vacía. Un fichero guardado con un formato anterior, sin contratos (HU-08-C8) o sin
  marcas de anulado (HU-13-C10), cumple el formato y se carga sin migración.
  - **Empleados:** cada elemento tiene los cinco campos de `Empleado`, todos obligatorios y con las restricciones de la
    sección 4, salvo la unicidad del `email`, que no se comprueba al cargar (P-07). Un `email` con mayúsculas o un
    `nombre` con espaciado al principio o al final cumplen el formato (P-08).
  - **Contratos:** cada elemento tiene los campos de `Contrato`, todos obligatorios salvo `fecha_fin` y `anulado`. Si falta
    `fecha_fin`, equivale a `null`, igual que al registrar: vale con `indefinido`, y con `temporal` o `prácticas` el
    fichero no cumple el formato. Al guardar, la API escribe siempre `fecha_fin`, con `null` si no tiene valor. Los datos
    cumplen RN-22, el `id_contrato` es mayor que 0 y no se repite, y el `id_empleado` es el de un empleado de la lista
    `empleados`, activo o de baja (P-38). Todo ello se exige también a los contratos anulados.
  - **Marca de anulado:** `anulado` es opcional y solo admite los booleanos JSON `true` y `false`. Con `false`, o si falta,
    el contrato no está anulado, y la marca no aparece ni en las respuestas ni en el siguiente guardado (RN-27). Con
    cualquier otro valor, también `null`, el fichero no cumple el formato (P-42).
  - **Campos desconocidos:** se admiten, pero se pierden en el siguiente guardado (P-13). PUEDEN contener números no
    finitos, aunque no sean JSON estándar (P-19).
  - **No cumple el formato** un fichero con texto no codificable en cualquier parte, también en un campo desconocido, ni
    uno que no se puede leer por un límite, aunque la causa esté en un campo desconocido (RN-15).
- **RN-29 (listado de contratos, con anulados):** sustituye a RN-24, que mostraba todos los contratos y solo admitía
  `vencidos`. Contiene solo contratos del empleado de la ruta, activo o de baja, y sale ordenado por `id_contrato`, de
  menor a mayor, con filtros o sin ellos y sea cual sea el orden en que estén guardados. Que no haya ninguno no es un error.
  - **Anulados:** sin el filtro `anulados`, o con `anulados=false`, contiene solo los que no están anulados; con
    `anulados=true`, solo los anulados, cada uno con su marca.
  - **Combinación:** con `vencidos` (RN-30) y `anulados` a la vez, contiene solo los que cumplen los dos.
  - **Consulta no válida:** si lleva un parámetro distinto de `vencidos` y `anulados`, se rechaza entera con 422, aunque
    los filtros sean correctos.
- **RN-30 (vencidos, sin los anulados):** sustituye a RN-25. Un contrato está vencido solo si su `fecha_fin` es anterior a
  hoy; el que termina hoy no lo está, y el que no tiene `fecha_fin` no lo está nunca. Con `vencidos=true`, el listado
  contiene solo los vencidos; con `vencidos=false`, solo los que no lo están. En los dos casos, los anulados solo aparecen
  si se piden (RN-29).
- **RN-31 (contratos que terminan entre dos fechas):** contiene los contratos de toda la empresa cuya `fecha_fin` es igual o
  posterior a `fin_desde` e igual o anterior a `fin_hasta`, sean de empleados activos o de baja. Uno sin `fecha_fin` no
  aparece nunca. Sale ordenado por `id_contrato`, de menor a mayor, y que no haya ninguno no es un error.
  - **Fechas:** las dos son obligatorias y PUEDEN ser la misma. Si `fin_desde` es posterior a `fin_hasta`, la consulta se
    rechaza con 422; solo se comprueba si las dos son válidas (P-43).
  - **Anulados:** el filtro `anulados` funciona como en RN-29.
  - **Consulta no válida:** cualquier parámetro distinto de los tres se rechaza con 422. El 422 incluye todos los datos no
    válidos a la vez. Si un parámetro se repite, solo cuenta su último valor (P-24).
- **RN-32 (filtros del listado de empleados, con nombre):** sustituye a RN-17, que no admitía buscar por nombre. Con
  `cargo`, el listado contiene solo a los empleados con ese cargo, activos y de baja; con `activo`, solo a los activos
  (`true`) o solo a los de baja (`false`); con `nombre`, solo a los que lo contienen (RN-33), activos y de baja. Con
  varios filtros, solo a los que los cumplen todos. Que no los cumpla nadie no es un error.
  - **Consulta no válida:** si el valor de algún filtro no es válido, la consulta entera se rechaza con 422, aunque los
    demás sean correctos. También si lleva un parámetro distinto de los tres (P-26).
  - **Repetidos:** si un filtro se repite, solo cuenta su último valor (P-24).
- **RN-33 (búsqueda por nombre):** un empleado se encuentra si su nombre contiene el texto buscado, seguido y en el mismo
  orden. Antes de comparar, se aplican estos cambios al texto buscado y al nombre, solo para la comparación: el nombre se
  guarda y se devuelve sin cambios.
  1. **Signos:** cada carácter se separa en su letra y sus signos, según la descomposición canónica de Unicode (NFD), y se
     quitan los signos (categoría Unicode `Mn`): tildes, virgulilla de la ñ, diéresis, cedilla y los demás. Así, `á`
     equivale a `a`, `ñ` a `n`, `ü` a `u` y `ç` a `c`, y da igual que el carácter esté escrito compuesto o descompuesto.
  2. **Mayúsculas:** no se distinguen, según el plegado completo de Unicode (*case folding*): `ß` equivale a `ss` y `ς`, a
     `σ`. No es la regla de los emails (P-20).
  3. **Espaciado:** al texto buscado, ya sin signos, se le quitan los caracteres de espaciado del principio y del final,
     los mismos que en RN-04. Si no queda nada, la consulta se rechaza con 422. El espaciado interior cuenta tal cual.

  Las letras que Unicode no descompone son letras distintas: `ø` no equivale a `o`, ni `ł` a `l` (P-44).
- **RN-34 (contratos solapados):** dos contratos se solapan si son del mismo empleado, ninguno está anulado y tienen al
  menos un día en común. La `fecha_fin` cuenta como día de contrato, y un contrato sin `fecha_fin` no termina nunca. No
  importa si el solape ya ha pasado ni si el empleado está activo o de baja.
  - **Aviso:** uno por cada pareja, con los datos de `Solape` (sección 4). `primer_dia` es la `fecha_inicio` más tardía de
    los dos; `ultimo_dia`, la `fecha_fin` más temprana, sin contar al que no la tenga, o `null` si no la tiene ninguno.
  - **Orden:** por `id_empleado`, después por `id_contrato_menor` y después por `id_contrato_mayor`, siempre de menor a
    mayor, sea cual sea el orden en que estén guardados los contratos.
  - **Consulta:** es de toda la empresa, con los datos de ese momento. Que no haya ningún solape no es un error. No tiene
    filtros: con cualquier parámetro se rechaza con 422.
  - **Registro y corrección:** los contratos solapados se aceptan (RN-23, RN-26), y esas respuestas no avisan del solape.
- **RN-35 (formato del fichero de datos, en SQLite):** *Sustituida por RN-41 (sprint 7).* Sustituye a RN-28, que describía un JSON. El fichero es una base de
  datos SQLite con las tablas `empleados` y `contratos` y las columnas de la sección 4, todas obligatorias; cualquiera de
  las dos tablas PUEDE estar vacía. Una base de datos cumple el formato por sus tablas, sus columnas y sus datos, no por las
  restricciones con que se crearon las tablas (P-47).
  - **Empleados:** cada fila cumple las restricciones de `Empleado` de la sección 4, con un `id` que no se repite. No se
    exige que el `email` sea único (HU-17-C11). Un `email` con mayúsculas o un `nombre` con espaciado al principio o al
    final cumplen el formato (P-08).
  - **Contratos:** cada fila cumple RN-22, también si está anulada, con un `id_contrato` mayor que 0 que no se repite y con
    el `id_empleado` de un empleado de la tabla `empleados`, activo o de baja (P-38).
  - **Valores:** son los de la tabla de la sección 4, sin convertirlos: el texto `"1"` no vale como `id`, ni un 2 como
    `activo` o como `anulado`.
  - **Tablas y columnas desconocidas:** se admiten y no aparecen en las respuestas (P-48).
  - **No cumple el formato** un fichero que no es una base de datos SQLite, también si tiene 0 bytes; uno cortado o que
    SQLite no puede leer entero porque su contenido no es coherente; uno al que le falta una tabla o una columna, ni uno con
    un texto que no es UTF-8 válido. Única salvedad: el corte de pocos bytes de RN-38.
- **RN-36 (lectura de los datos):** sustituye a RN-09, que los cargaba en memoria al arrancar. Los empleados y los contratos
  del directorio son siempre los que hay en el fichero de datos en el momento de cada petición; la API no guarda otra copia.
  Se devuelven con los mismos valores: ni el `email` se pasa a minúsculas ni el `nombre` se recorta (P-08). La API no lee ni
  escribe ningún fichero JSON. *Ampliada por HU-18-C1 (sprint 7): tampoco ningún fichero SQLite.*
- **RN-37 (arranque sin fichero de datos):** *Sustituida por RN-42 (sprint 7).* Sustituye a RN-10. Si al arrancar no existe el fichero de datos, la API lo crea
  con las dos tablas vacías, y también su carpeta si falta, antes de atender peticiones (P-46).
  - **Creación completa o nada:** el fichero solo aparece en su ruta cuando ya cumple RN-35. Si la creación falla con un
    error, sigue sin existir y no queda ningún fichero temporal. Si el proceso se interrumpe, no existe o está completo;
    PUEDE quedar un fichero temporal, que no impide los arranques siguientes.
  - **Si no se puede crear:** la API no arranca y avisa con un error que indica la ruta (P-50).
- **RN-38 (arranque con un fichero de datos que no sirve):** *Sustituida por RN-43 (sprint 7).* Sustituye a RN-11. Si al arrancar existe el fichero de datos,
  pero está dañado, está bloqueado o la API no tiene permiso para leerlo, la API no arranca, avisa con un error que indica la
  ruta y no lo modifica: queda idéntico, y no se le añade ninguna tabla. El error de un fichero dañado está en P-47, y el de
  uno que no se puede leer, en P-50.
  - **Corte de pocos bytes:** si al fichero le falta menos de una página de SQLite (4096 bytes) y todas las filas siguen siendo
    válidas, el corte PUEDE no detectarse; en ese caso, la API arranca. El humano lo acepta como `WARNING`, no KO, y no se añade
    ninguna comprobación. Si alguna fila deja de ser válida, el fichero está dañado y la API no arranca.
- **RN-39 (guardado seguro):** *Sustituida por RN-44 (sprint 7).* Sustituye a RN-13, que hablaba de un fichero reescrito entero y de los datos en memoria. Sus
  garantías siguen.
  - **Si un guardado falla con un error,** el cambio no se acepta y no queda nada a medias: el fichero de datos conserva el
    contenido anterior, también al volver a arrancar, y no queda ningún fichero auxiliar. El `id` o el `id_contrato` que le
    tocaba sigue libre para el siguiente. Vale también si falla porque ese `id` supera un límite de escritura (P-49).
  - **Si además no se puede deshacer:** cuando la escritura falla con el fichero ya a medio modificar y el sistema tampoco deja
    devolverlo a como estaba, PUEDEN quedar el fichero modificado y, en su carpeta, el fichero auxiliar de SQLite (`-journal`)
    con lo necesario para recuperarlo. SQLite recupera los datos anteriores la siguiente vez que abre el fichero y puede
    escribir en él, sin perder ni mezclar nada.
  - **Si el proceso termina de repente durante un guardado,** al volver a arrancar están completos los datos de antes del
    cambio o los de después, nunca una mezcla. Que SQLite recupere entonces los datos de antes no cuenta como modificar el
    fichero. El corte de luz queda fuera de alcance.
  - **Un solo fichero:** al terminar cada petición, todos los datos están en el fichero de datos. En su carpeta la API no
    deja ningún otro, salvo si el proceso se interrumpe o si un guardado que falla no se puede deshacer.
- **RN-40 (fichero de datos que deja de servir con la API en marcha):** *Sustituida por RN-45 (sprint 7).* Una consulta o un cambio responde 500 (P-11) si no puede
  leer o guardar los datos que necesita, o si esos datos no son válidos. En su lugar nunca responde una lista vacía ni un 404.
  Los datos que necesita cada petición están en la sección 5 (P-54).
  - **Siempre 500:** si el fichero se ha borrado, está bloqueado o la API ha perdido el permiso para leerlo, porque no se puede
    leer ningún dato. También si está cortado y le falta al menos una página entera de SQLite (4096 bytes), por el mismo motivo.
  - **Corte menor que una página:** SQLite sigue leyendo el fichero y el daño solo afecta a su última página. Vale entonces la
    regla general: 500 solo si la petición necesita datos que han quedado ilegibles o no válidos (P-53).
  - **No se toca:** cuando una petición responde 500, la API no crea otro fichero ni modifica el que hay. Si se ha borrado, sigue
    sin existir; en los demás casos, queda idéntico, salvo si falla un guardado y no se puede deshacer (RN-39).
  - **Vuelta a la normalidad:** si deja de estar bloqueado o la API recupera el permiso, se sigue trabajando sin reiniciar,
    con los datos de antes.
  - **Daño en otros datos:** el fichero entero solo se comprueba al arrancar (RN-38), nunca en una petición (P-53). Si el daño
    está en datos que la petición no necesita, la petición responde con normalidad y, si es un cambio, se guarda, sin tocar los
    datos dañados. El daño se nota al usar esos datos o al volver a arrancar.
  - **Si se puede leer pero no escribir:** las consultas responden con normalidad y solo fallan los cambios. Un cambio que se
    rechaza con un 404 o un 409 recibe esa respuesta, no el 500 (P-51).
  - **Espera:** si el fichero está bloqueado, también solo para escribir, la API espera unos 5 segundos antes de fallar, aquí y
    al arrancar (RN-38). Si el bloqueo termina durante la espera, sigue con normalidad (P-52).
- **RN-41 (formato de la base de datos, en PostgreSQL):** sustituye a RN-35, que describía SQLite. La base de datos tiene las
  tablas `empleados` y `contratos` con las columnas de la sección 4, todas obligatorias; cualquiera de las dos tablas PUEDE
  estar vacía. Cumple el formato por sus tablas, sus columnas y sus datos, no por las restricciones ni por el tipo con que se
  declararon las columnas (P-57).
  - **Empleados:** cada fila cumple las restricciones de `Empleado` de la sección 4, con un `id` que no se repite. No se
    exige que el `email` sea único (HU-17-C11). Un `email` con mayúsculas o un `nombre` con espaciado al principio o al
    final cumplen el formato (P-08).
  - **Contratos:** cada fila cumple RN-22, también si está anulada, con un `id_contrato` mayor que 0 que no se repite y con
    el `id_empleado` de un empleado de la tabla `empleados`, activo o de baja (P-38).
  - **Valores:** son de los tipos de la sección 4, sin convertirlos: un 1 no vale como `activo`, ni el texto `"1"` como `id`.
    Tampoco valen una fecha que no se puede escribir como `AAAA-MM-DD`, como la fecha `infinity` de PostgreSQL, ni un
    salario infinito o `NaN`.
  - **Tablas y columnas desconocidas:** se admiten y no aparecen en las respuestas (P-48).
  - **No cumple el formato** una base de datos con una sola de las dos tablas o a la que le falta una columna. Si no tiene
    ninguna de las dos, se aplica RN-42.
- **RN-42 (tablas al arrancar):** sustituye a RN-37. Al arrancar, antes de atender peticiones, la API mira qué tablas hay:
  - **Ninguna de las dos:** las crea vacías, las dos o ninguna. Si la creación falla, no queda ninguna, la API no arranca y
    avisa (RN-43).
  - **Las dos:** no las crea ni las cambia, y comprueba que la base de datos cumple RN-41.
  - **Solo una:** la base de datos está dañada (RN-43). La que falta no se crea (HU-18-C7).

  `storage.crear_tablas()` crea las tablas que falten, también si falta solo una, y nunca borra datos (sección 8). No choca con
  HU-18-C7, porque al arrancar la API solo la usa si no hay ninguna.
- **RN-43 (arranque que falla):** sustituye a RN-38. En estos casos la API no arranca, no atiende peticiones, no modifica la
  base de datos y avisa con el error de P-59:
  - `DATABASE_URL` falta o está vacía (RN-46);
  - no se puede conectar: servidor parado, usuario o contraseña incorrectos, base de datos inexistente o dirección mal
    escrita. La API no crea la base de datos;
  - no se pueden crear las tablas (RN-42);
  - no se pueden leer las tablas, por ejemplo porque están bloqueadas;
  - la base de datos está dañada, porque no cumple RN-41.

  Si no puede conectar, avisa en unos 5 segundos como mucho. Si las tablas están bloqueadas, espera unos 5 segundos: si el
  bloqueo termina antes, arranca con normalidad (P-60). Si se pueden leer, pero no escribir, arranca (P-51).
- **RN-44 (guardado seguro):** sustituye a RN-39, que hablaba del fichero de SQLite. Sus garantías sobre los datos siguen.
  - **Si un guardado falla con un error,** el cambio no se acepta y no queda nada a medias: la base de datos conserva los datos
    anteriores, también al volver a arrancar. El `id` o el `id_contrato` que le tocaba sigue libre para el siguiente. Vale
    también si falla porque ese `id` supera un límite de escritura (P-58).
  - **Si se corta la conexión o el proceso termina de repente durante un guardado,** quedan completos los datos de antes del
    cambio o los de después, nunca una mezcla. Si se corta justo al confirmar, la API PUEDE responder 500 aunque el cambio haya
    quedado guardado, porque no puede saberlo.
- **RN-45 (base de datos que falla con la API en marcha):** sustituye a RN-40. Una consulta o un cambio responde 500 (P-11) si no
  puede leer o guardar los datos que necesita, o si esos datos no son válidos. En su lugar nunca responde una lista vacía ni un
  404. Los datos que necesita cada petición están en la sección 5 (P-54).
  - **Siempre 500:** si PostgreSQL está parado, no se puede conectar o las tablas están bloqueadas, porque no se puede leer
    ningún dato.
  - **No se toca:** cuando una petición responde 500, la API no crea ninguna tabla ni modifica los datos, salvo lo que RN-44
    dice de una conexión que se corta al confirmar.
  - **Vuelta a la normalidad:** cuando PostgreSQL vuelve o termina el bloqueo, se sigue trabajando sin reiniciar la API, con los
    datos de antes.
  - **Daño en otros datos:** la base de datos entera solo se comprueba al arrancar (RN-43), nunca en una petición (P-53). Si el
    daño está en datos que la petición no necesita, la petición responde con normalidad y, si es un cambio, se guarda, sin
    tocar los datos dañados. El daño se nota al usar esos datos o al volver a arrancar.
  - **Si se puede leer pero no escribir:** las consultas responden con normalidad y solo fallan los cambios. Un cambio que se
    rechaza con un 404 o un 409 recibe esa respuesta, no el 500 (P-51).
  - **Espera:** si las tablas están bloqueadas, también solo para escribir, la petición espera unos 5 segundos antes de fallar.
    Si el bloqueo termina durante la espera, sigue con normalidad (P-60).
- **RN-46 (configuración de la conexión):** la dirección, el usuario, la contraseña y el nombre de la base de datos se leen de la
  variable `DATABASE_URL`, del sistema o de `.env` (P-61). Si está en los dos sitios, manda la del sistema, también si está
  vacía. Si falta o está vacía, la API no arranca (RN-43).
  - **Contraseña:** no aparece en el código, en git, en las respuestas ni en los avisos, tampoco en la traza del error ni con
    una dirección mal escrita.
- **RN-47 (carácter nulo en el nombre):** si el `nombre` de un alta o de una actualización contiene el carácter nulo, esté donde
  esté, la petición se rechaza con 422 y no se guarda nada (RN-06, RN-18). En la búsqueda por nombre no se rechaza: se busca como
  cualquier otro carácter y, como ningún nombre guardado lo tiene, no encuentra a nadie.
- **RN-48 (base de datos de los tests):** la suite usa solo la base de datos de `TEST_DATABASE_URL`, que se lee como
  `DATABASE_URL` (RN-46), y nunca se conecta a la de `DATABASE_URL`. Antes de conectarse y de borrar nada, se para entera, con un
  aviso que nombra `TEST_DATABASE_URL` y no muestra la contraseña, si se da alguno de estos casos:
  - `TEST_DATABASE_URL` falta o está vacía;
  - el nombre de su base de datos no acaba en `_test`;
  - apunta a la misma base de datos que `DATABASE_URL` (P-62).

## 7. Criterios de aceptación

Datos de ejemplo que usan los criterios:

| Nombre corto | Empleado guardado |
|--------------|-------------------|
| Ana | `{"id": 1, "nombre": "Ana López", "email": "ana@empresa.com", "cargo": "desarrollador", "activo": true}` |
| Luis | `{"id": 2, "nombre": "Luis Pérez", "email": "luis@empresa.com", "cargo": "analista", "activo": true}` |
| Marta | `{"id": 3, "nombre": "Marta Ruiz", "email": "marta@empresa.com", "cargo": "soporte", "activo": false}` |
| Eva | `{"nombre": "Eva Gil", "email": "eva@empresa.com", "cargo": "manager"}` (solo como datos de entrada) |

| Nombre corto | Contrato guardado |
|--------------|-------------------|
| Temporal de Ana | `{"id_contrato": 1, "id_empleado": 1, "fecha_inicio": "2026-01-01", "fecha_fin": "2026-06-30", "salario_anual": 24000.5, "tipo": "temporal"}` |
| Indefinido de Luis | `{"id_contrato": 2, "id_empleado": 2, "fecha_inicio": "2025-09-01", "fecha_fin": null, "salario_anual": 30000, "tipo": "indefinido"}` |
| Prácticas de Ana | `{"id_contrato": 3, "id_empleado": 1, "fecha_inicio": "2026-03-01", "fecha_fin": "2026-12-31", "salario_anual": 18000, "tipo": "prácticas"}` |
| Temporal de Marta | `{"id_contrato": 4, "id_empleado": 3, "fecha_inicio": "2025-01-15", "fecha_fin": "2025-12-31", "salario_anual": 21000.75, "tipo": "temporal"}` |

- "El alta de Ana" (o de Luis) es un `POST /empleados` con su `nombre`, `email` y `cargo`.
- "No se guarda nada" se comprueba como indica RN-06.
- "Actualizo a Ana" (o a Marta) es un `PUT /empleados/{id}` con su `id` en la ruta y su `nombre`, `email`,
  `cargo` y `activo` en el cuerpo, cambiando solo lo que se indica.
- "Ana queda como estaba" significa que `GET /empleados/1` devuelve 200 con exactamente el empleado de antes
  de la petición y que el contenido del fichero de datos es idéntico al de antes. Vale igual para Marta, con
  `GET /empleados/3`.
- Si no se dice otra cosa, el directorio empieza vacío.
- `\ud800` es el escape JSON de seis caracteres, escrito así en el cuerpo de la petición. En CA-51, `\"`
  es el escape JSON de las comillas.
- `NaN`, `Infinity`, `-Infinity` y `1e999` se escriben en el cuerpo sin comillas. En CA-58, CA-59 y CA-182, `\xff`
  y `\xfe` son un solo byte cada uno, con ese valor hexadecimal, y el resto del cuerpo es ASCII.
- Si no se dice otra cosa, el cuerpo se envía con `Content-Type: application/json`.
- "El email largo" de CA-61 tiene, en este orden: 20 letras `İ` (U+0130), `@`, tres grupos de 63 letras `a`
  seguidos cada uno de un punto, y `com`. En Python: `"\u0130" * 20 + "@" + ("a" * 63 + ".") * 3 + "com"`.
  Ocupa 236 bytes en UTF-8 y, en minúsculas, 256; el máximo es 254.
- "El guardado falla" significa que, mientras dura la petición, PostgreSQL da un error cuando la fila ya se ha escrito, pero
  no se ha confirmado, como con el disco lleno. El test lo consigue con un *trigger* `AFTER INSERT OR UPDATE` que lanza una
  excepción en las dos tablas, y lo quita al terminar la petición. Las consultas siguen funcionando.
- "La conexión se corta durante el guardado" es lo mismo, pero el *trigger* termina su propia conexión con
  `pg_terminate_backend(pg_backend_pid())` en lugar de lanzar una excepción.
- El código 500 (P-11) solo se comprueba en CA-49, CA-95, CA-102, CA-131, CA-190, CA-199, CA-291, CA-292, CA-294, CA-295,
  CA-297, CA-299, CA-300, CA-305, CA-309 y CA-326 a CA-328; para recibirlo en un test hay que usar
  `TestClient(app, raise_server_exceptions=False)`.
- "La API ha arrancado con X, Y y Z guardados, en ese orden" significa que el fichero de datos se prepara
  antes, insertando las filas en ese orden, y después arranca la API. Es la única
  forma de tener empleados guardados en otro orden o con datos sin normalizar. Vale igual para los contratos.
- Los datos se preparan en las tablas que crea `storage.crear_tablas()`. Si esas tablas no los admiten, por ejemplo con un
  `id` repetido o un dato que falta, se usan "tablas sin restricciones": las mismas tablas y columnas, con los mismos tipos de
  la sección 4, creadas por el test sin clave primaria, `NOT NULL` ni ninguna otra restricción. Cumplen RN-41.
- Un empleado o un contrato guardado se escribe aquí como en las respuestas, aunque en la base de datos sea una fila
  (sección 4): `null` es `NULL`, y un contrato sin `anulado` tiene esa columna a falso. "Sin" un dato o "le falta" un dato
  significa que su columna vale `NULL`.
- "El fichero de datos contiene exactamente `{"empleados": [...], "contratos": [...]}`", o la lista de una de las dos, significa
  que cada tabla tiene exactamente esas filas, leídas en el orden de su `id` o su `id_contrato`. "No contiene `apodo`" (o
  `departamento`) significa que ese texto no aparece en los nombres de las tablas y sus columnas ni en ninguna fila.
- "El contenido del fichero es idéntico al de antes", o el de la base de datos, significa que están las mismas tablas, con las
  mismas columnas y los mismos tipos, y exactamente las mismas filas. Lo lee el test con otra conexión.
- "`<nombre>`" es el nombre de la base de datos de los tests.
- "El fichero de datos está bloqueado", o la base de datos, significa que otra conexión, abierta por el test, tiene reservadas
  las dos tablas con `LOCK TABLE ... IN ACCESS EXCLUSIVE MODE`, que no deja ni leerlas. "Bloqueado solo para escribir" es lo
  mismo con `IN EXCLUSIVE MODE`. El contenido se lee antes de bloquear y después de desbloquear.
- "PostgreSQL está parado" significa que `storage.URL_DB` apunta a un puerto de `127.0.0.1` en el que no escucha nadie, y
  "PostgreSQL vuelve", que recupera su valor (P-63).
- "La base de datos es de solo lectura" significa que `storage.URL_DB` lleva la opción
  `options=-c default_transaction_read_only=on`, codificada como pide una dirección.
- "En otro proceso" significa que el test ejecuta Python en un proceso aparte, desde una carpeta temporal, con las variables y
  el `.env` que se indican. Ese `.env` y esas direcciones son inventados: nunca los del proyecto.
- "El bloqueo termina durante la espera" significa que el test lo suelta 1 segundo después de enviar la petición, o de empezar a
  arrancar la API, desde otro hilo. No se comprueba cuánto tarda la respuesta.
- "Otro programa ha cambiado" un dato o ha borrado una tabla significa que lo hace el test con otra conexión, que cierra antes de
  seguir, cuando la API ya ha arrancado con datos válidos.
- "Las doce peticiones" son `GET /empleados`, `GET /empleados/1`, el alta de Eva, la actualización de Ana con
  `cargo="manager"`, `DELETE /empleados/1`, `GET /empleados/1/contratos`, el registro del temporal de Ana,
  `GET /contratos?fin_desde=2026-01-01&fin_hasta=2026-12-31`, `GET /contratos/solapados`, `GET /contratos/1`, la corrección del
  temporal de Ana con `salario_anual=26000` y `DELETE /contratos/1`. "Las tres peticiones" son `GET /empleados`,
  `GET /empleados/4` y el alta de Eva.
- "Registro el temporal de Ana" (o cualquier otro contrato de ejemplo) es un
  `POST /empleados/{id_empleado}/contratos` con su `fecha_inicio`, `fecha_fin`, `salario_anual` y `tipo` en el
  cuerpo, cambiando solo lo que se indica. Si su `fecha_fin` es `null`, no se envía.
- "No se guarda ningún contrato" significa que el contenido del fichero de datos es idéntico al de antes de la
  petición.
- "Hoy es 2026-10-01" significa que `storage.hoy` se ha sustituido por una función que devuelve esa fecha
  (sección 8).
- "El temporal de Ana, anulado" (o cualquier otro contrato de ejemplo) es ese contrato con un séptimo campo,
  `"anulado": true`. Si no se dice "anulado", el contrato tiene exactamente los seis campos de la tabla.
- "Corrijo el temporal de Ana" (o cualquier otro) es un `PUT /contratos/{id_contrato}` con su `fecha_inicio`,
  `fecha_fin`, `salario_anual` y `tipo` en el cuerpo, cambiando solo lo que se indica. Si su `fecha_fin` es `null`, no se
  envía.
- "Anulo el temporal de Ana" (o cualquier otro) es un `DELETE /contratos/{id_contrato}` con su `id_contrato`.
- "El contrato queda como estaba" significa que `GET /contratos/{id_contrato}` devuelve 200 con exactamente el contrato
  de antes de la petición y que el contenido del fichero de datos es idéntico al de antes.
- "El temporal de Luis" es el indefinido de Luis con `fecha_fin="2026-12-31"` y `tipo="temporal"`; conserva el
  `id_contrato` 2.
- "El solape de Ana" es `{"id_empleado": 1, "id_contrato_menor": 1, "id_contrato_mayor": 3, "primer_dia": "2026-03-01",
  "ultimo_dia": "2026-06-30"}`, el del temporal y las prácticas de Ana.
- Los valores de la consulta se escriben aquí sin codificar; en la URL se envían en UTF-8 con la codificación `%`.
  `U+0301` es el signo de la tilde suelto: `o` seguida de `U+0301` es la forma descompuesta de `ó`.

### Alta de empleados

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-01 | `POST /empleados` · HU-01-C1 | el directorio está vacío | envío `{"nombre": "Ana López", "email": "ana@empresa.com", "cargo": "desarrollador"}` | recibo 201 y el cuerpo es exactamente el de Ana, con `id=1` y `activo=true` |
| CA-02 | `POST /empleados` · HU-01-C2 | el directorio está vacío | envío el alta de Ana con `cargo` `desarrollador`, `analista`, `manager` o `soporte` (un caso por cargo) | recibo 201 y el mismo `cargo` |
| CA-03 | `POST /empleados` · RN-06 · P-01 · HU-01-C3 | el directorio está vacío | envío el alta de Ana con `email="ana-empresa"` | recibo 422 y no se guarda nada |
| CA-04 | `POST /empleados` · RN-06 · P-01 · HU-01-C4 | el directorio está vacío | envío el alta de Ana con `cargo="director"` | recibo 422 y no se guarda nada |
| CA-05 | `POST /empleados` · RN-06 · P-01 · HU-01-C5 | el directorio está vacío | envío el alta de Ana sin `nombre` | recibo 422 y no se guarda nada |
| CA-06 | `POST /empleados` · RN-06 · P-01 · HU-01-C5 | el directorio está vacío | envío el alta de Ana sin `email` | recibo 422 y no se guarda nada |
| CA-07 | `POST /empleados` · RN-06 · P-01 · HU-01-C5 | el directorio está vacío | envío el alta de Ana sin `cargo` | recibo 422 y no se guarda nada |
| CA-08 | `POST /empleados` · RN-04, RN-06 · P-01 · HU-01-C10 | el directorio está vacío | envío el alta de Ana con `nombre=""` | recibo 422 y no se guarda nada |
| CA-09 | `POST /empleados` · RN-04, RN-06 · P-01 · HU-01-C10 | el directorio está vacío | envío el alta de Ana con `nombre="   "` | recibo 422 y no se guarda nada |
| CA-10 | `POST /empleados` · RN-08, RN-36 · HU-01-C6, HU-17-C3, HU-18-C3 | he dado de alta a Ana | paro la API, la vuelvo a arrancar y pido `GET /empleados/1` | recibo 200 y el cuerpo es exactamente el de Ana |
| CA-11 | `POST /empleados` · RN-08, RN-41 · HU-01-C6 | el directorio está vacío | doy de alta a Ana | el fichero de datos contiene exactamente `{"empleados": [<Ana>], "contratos": []}`, sin parar la API |
| CA-12 | `POST /empleados` · RN-01 · HU-01-C7 | el directorio está vacío | doy de alta a Ana y después a Luis | recibo `id=1` y después `id=2` |
| CA-13 | `POST /empleados` · RN-01 · HU-01-C7 | la API ha arrancado con Ana, Luis y Marta guardados (Marta, la última, de baja) | doy de alta a Eva | recibo 201 con `id=4` |
| CA-14 | `POST /empleados` · RN-03, RN-05 · HU-01-C8 | el directorio está vacío | envío el alta de Ana con `activo=false` | recibo 201 con `activo=true` |
| CA-15 | `POST /empleados` · RN-02, RN-06 · P-01 · HU-01-C9 | he dado de alta a Ana | envío el alta de Eva con `email="ANA@empresa.com"` | recibo 409 con `{"detail": "Ya existe un empleado con ese email"}` y no se guarda nada |
| CA-16 | `POST /empleados` · RN-02, RN-06 · P-01 · HU-01-C9 | la API ha arrancado con Ana guardada con `activo=false` | envío el alta de Eva con `email="ANA@empresa.com"` | recibo 409 con `{"detail": "Ya existe un empleado con ese email"}` y no se guarda nada |
| CA-17 | `POST /empleados` · RN-01, RN-05 · HU-01-C11 | el directorio está vacío | envío el alta de Ana con `id=50` | recibo 201 con `id=1` |
| CA-18 | `POST /empleados` · RN-02 · P-02 · HU-01-C1 | el directorio está vacío | envío el alta de Ana con `email="Ana@EMPRESA.com"` | recibo 201 con `email="ana@empresa.com"` |
| CA-19 | `POST /empleados` · RN-04 · P-03 · HU-01-C1 | el directorio está vacío | envío el alta de Ana con `nombre=" \tAna\tLópez\n "` (`\t` es un tabulador y `\n`, un salto de línea) | recibo 201 con `nombre="Ana\tLópez"` |
| CA-35 | `POST /empleados` · RN-04, RN-06 · P-01, P-03 · HU-01-C10 | el directorio está vacío | envío el alta de Ana con `nombre=" \t\n"` | recibo 422 y no se guarda nada |
| CA-36 | `POST /empleados` · RN-02, RN-06 · P-01, P-08 · HU-01-C9 | la API ha arrancado con Ana guardada con `email="Ana@EMPRESA.com"` | envío el alta de Eva con `email="ana@empresa.com"` | recibo 409 con `{"detail": "Ya existe un empleado con ese email"}` y no se guarda nada |
| CA-42 | `POST /empleados` · RN-06, RN-12 · P-01 · HU-01-C6 | he dado de alta a Ana | envío el alta de Eva con `nombre="Eva \ud800"` | recibo 422 y no se guarda nada |
| CA-43 | `POST /empleados` · RN-06, RN-12 · P-01 · HU-01-C3 | he dado de alta a Ana | envío el alta de Eva con `email="eva\ud800@empresa.com"` | recibo 422 y no se guarda nada |
| CA-44 | `POST /empleados` · RN-06, RN-12 · P-01 · HU-01-C4 | he dado de alta a Ana | envío el alta de Eva con `cargo="manager\ud800"` | recibo 422 y no se guarda nada |
| CA-45 | `POST /empleados` · RN-12 · P-15 · HU-01-C3, HU-01-C4, HU-01-C6 | el directorio está vacío | envío el alta de Eva con el `nombre` de CA-42, el `email` de CA-43 o el `cargo` de CA-44 (un caso por campo) | recibo 422 y `detail` tiene un solo elemento, con exactamente los campos `loc`, `msg` y `type`, y `loc` es `["body", "<campo>"]` |
| CA-46 | `POST /empleados` · RN-06, RN-12 · P-15 · HU-01-C5 | el directorio está vacío | envío el alta de Eva sin `cargo` y con un campo desconocido `apodo="\ud800"` | recibo 422, `detail` tiene un solo elemento, con exactamente los campos `loc`, `msg` y `type`, `loc` es `["body", "cargo"]` y no se guarda nada |
| CA-47 | `POST /empleados` · RN-05, RN-12 · P-04 · HU-01-C1 | el directorio está vacío | envío el alta de Ana con un campo desconocido `apodo="\ud800"` | recibo 201 y el cuerpo es exactamente el de Ana |
| CA-49 | `POST /empleados` · RN-08, RN-44 · P-11 · HU-01-C6, HU-17-C5, HU-18-C2, HU-18-C9 | la API ha arrancado con Ana, Luis y Marta guardados | envío el alta de Eva y el guardado falla; después pido `GET /empleados/4` y repito el alta de Eva sin que falle el guardado | recibo 500, después 404 con `{"detail": "Empleado no encontrado"}` y, por último, 201 con `id=4` |
| CA-51 | `POST /empleados` · RN-06, RN-12 · P-01 · HU-01-C3 | el directorio está vacío | envío el alta de Eva con `email="\"Eva \ud800\" <eva@empresa.com>"` | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "email"]` y no se guarda nada |
| CA-52 | `POST /empleados` · P-01, P-15 · HU-01-C3 | el directorio está vacío | envío el alta de Ana con `email="ana-empresa"` | recibo 422, `detail` tiene un solo elemento e incluye `input="ana-empresa"` |
| CA-53 | `POST /empleados` · RN-06, RN-14 · P-15 · HU-01-C5 | el directorio está vacío | envío el alta de Eva con `nombre` `NaN`, `Infinity`, `-Infinity`, `1e999` o `[NaN]` (un caso por valor) | recibo 422, `detail` tiene un solo elemento, con exactamente los campos `loc`, `msg` y `type`, `loc` es `["body", "nombre"]` y no se guarda nada |
| CA-54 | `POST /empleados` · RN-06, RN-14 · P-15 · HU-01-C3, HU-01-C4 | el directorio está vacío | envío el alta de Eva con `email` o `cargo` `NaN` (un caso por campo) | recibo 422, `detail` tiene un solo elemento, con exactamente los campos `loc`, `msg` y `type`, `loc` es `["body", "<campo>"]` y no se guarda nada |
| CA-55 | `POST /empleados` · RN-06, RN-14 · P-15 · HU-01-C5 | el directorio está vacío | envío `NaN` o `[NaN]` como cuerpo entero (un caso por cuerpo) | recibo 422, `detail` tiene un solo elemento, con exactamente los campos `loc`, `msg` y `type`, `loc` es `["body"]` y no se guarda nada |
| CA-56 | `POST /empleados` · RN-06, RN-14 · P-15 · HU-01-C5 | el directorio está vacío | envío el alta de Eva sin `nombre` y con un campo desconocido `puntos` `NaN` | recibo 422, `detail` tiene un solo elemento, con exactamente los campos `loc`, `msg` y `type`, `loc` es `["body", "nombre"]` y no se guarda nada |
| CA-57 | `POST /empleados` · RN-05, RN-14 · P-04 · HU-01-C1 | el directorio está vacío | envío el alta de Ana con un campo desconocido `puntos` `NaN` | recibo 201 y el cuerpo es exactamente el de Ana |
| CA-58 | `POST /empleados` · RN-06, RN-14 · P-15 · HU-01-C5 | el directorio está vacío | envío el cuerpo `\xff\xfe` sin `Content-Type`, `{"nombre":"\xff"}` sin `Content-Type` o `\xff` con `Content-Type: text/plain` (un caso por cuerpo) | recibo 422, `detail` tiene un solo elemento, con exactamente los campos `loc`, `msg` y `type`, `loc` es `["body"]` y no se guarda nada |
| CA-59 | `POST /empleados` · RN-06, RN-14 · P-16 · HU-01-C5 | el directorio está vacío | envío el cuerpo `{"nombre":"\xff"}` con `Content-Type: application/json` | recibo 400 con `{"detail": "There was an error parsing the body"}` y no se guarda nada |
| CA-60 | `POST /empleados` · RN-06, RN-14 · P-15 · HU-01-C5 | el directorio está vacío | envío el alta completa de Ana sin `Content-Type` | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body"]`, incluye `input` y no se guarda nada |
| CA-61 | `POST /empleados` · RN-02, RN-06 · P-01 · HU-01-C3 | el directorio está vacío | envío el alta de Ana con el email largo | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "email"]`, su `input` es el email enviado y no se guarda nada |
| CA-329 | `POST /empleados` · RN-06, RN-47 · P-01 · HU-18-C10 | he dado de alta a Ana | envío el alta de Eva con `nombre` `"Eva\u0000Gil"`, `"\u0000Eva"` o `"Eva\u0000"` (un caso por valor) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "nombre"]` y no se guarda nada |

### Consulta de un empleado

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-20 | `GET /empleados/{id}` · HU-02-C1 | he dado de alta a Ana y a Luis | pido `GET /empleados/2` | recibo 200 y el cuerpo es exactamente el de Luis |
| CA-21 | `GET /empleados/{id}` · HU-02-C1 | la API ha arrancado con Ana, Luis y Marta guardados | pido `GET /empleados/3` | recibo 200 y el cuerpo es exactamente el de Marta, con `activo=false` |
| CA-22 | `GET /empleados/{id}` · P-01 · HU-02-C2 | el directorio está vacío | pido `GET /empleados/1` | recibo 404 con `{"detail": "Empleado no encontrado"}` |
| CA-23 | `GET /empleados/{id}` · P-05 · HU-02-C2 | el directorio está vacío | pido `GET /empleados/abc` | recibo 422 |
| CA-39 | `GET /empleados/{id}` · P-01, P-05 · HU-02-C2 | el directorio está vacío | pido `GET /empleados/0` y `GET /empleados/-1` (un caso por id) | recibo 404 con `{"detail": "Empleado no encontrado"}` |

### Listado de empleados

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-62 | `GET /empleados` · RN-16 · HU-04-C1 | he dado de alta a Ana, a Luis y a Eva | pido `GET /empleados` | recibo 200 y el cuerpo es exactamente la lista `[<Ana>, <Luis>, <Eva>]`, con Eva con `id=3` y `activo=true` |
| CA-63 | `GET /empleados` · RN-16 · HU-04-C2 | el directorio está vacío | pido `GET /empleados` | recibo 200 y el cuerpo es `[]` |
| CA-64 | `GET /empleados` · RN-16 · HU-04-C3 | la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja) | pido `GET /empleados` | recibo 200 y el cuerpo es exactamente `[<Ana>, <Luis>, <Marta>]` |
| CA-65 | `GET /empleados` · RN-16 · HU-04-C4 | la API ha arrancado con Marta (`id=3`), Ana (`id=1`) y Luis (`id=2`) guardados, en ese orden | pido `GET /empleados` | recibo 200 y el cuerpo es exactamente `[<Ana>, <Luis>, <Marta>]` |
| CA-66 | `GET /empleados` · RN-32 · HU-05-C1 | he dado de alta a Ana, a Luis y a Eva, esta con `cargo="desarrollador"` | pido `GET /empleados?cargo=desarrollador` | recibo 200 y el cuerpo es exactamente `[<Ana>, <Eva>]`, con Eva con `id=3`, `cargo="desarrollador"` y `activo=true` |
| CA-67 | `GET /empleados` · RN-32 · HU-05-C2 | la API ha arrancado con Ana, Luis y Marta guardados, en ese orden | pido `GET /empleados?activo=true` | recibo 200 y el cuerpo es exactamente `[<Ana>, <Luis>]` |
| CA-68 | `GET /empleados` · RN-32 · HU-05-C2 | la API ha arrancado con Ana, Luis y Marta guardados, en ese orden | pido `GET /empleados?activo=false` | recibo 200 y el cuerpo es exactamente `[<Marta>]` |
| CA-69 | `GET /empleados` · RN-32 · HU-05-C3 | he dado de alta a Ana y a Luis | pido `GET /empleados?cargo=manager` | recibo 200 y el cuerpo es `[]` |
| CA-70 | `GET /empleados` · RN-32 · P-01 · HU-05-C4 | he dado de alta a Ana | pido `GET /empleados?cargo=director` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "cargo"]` |
| CA-71 | `GET /empleados` · RN-32 · HU-05-C5 | la API ha arrancado con Ana, Luis y Marta guardados, en ese orden, y Marta con `cargo="desarrollador"` | pido `GET /empleados?cargo=desarrollador&activo=true` | recibo 200 y el cuerpo es exactamente `[<Ana>]` |
| CA-72 | `GET /empleados` · RN-32 · P-01 · HU-05-C6 | he dado de alta a Ana | pido `GET /empleados?activo=quizás` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "activo"]` |
| CA-73 | `GET /empleados` · RN-16, RN-32 · HU-05-C7 | la API ha arrancado con Marta (`id=3`), Luis (`id=2`) y Ana (`id=1`) guardados, en ese orden, y Marta con `cargo="desarrollador"` | pido `GET /empleados?cargo=desarrollador` | recibo 200 y el cuerpo es exactamente `[<Ana>, <Marta>]`, con Marta con `cargo="desarrollador"` |
| CA-74 | `GET /empleados` · RN-32 · P-01, P-23 · HU-05-C4, HU-05-C6 | he dado de alta a Ana | pido `GET /empleados?cargo=` y `GET /empleados?activo=` (un caso por filtro) | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "<filtro>"]` |
| CA-75 | `GET /empleados` · RN-32 · P-01, P-26 · HU-05-C8 | he dado de alta a Ana | pido `GET /empleados?puesto=analista` y `GET /empleados?cargo=analista&puesto=x` (un caso por consulta) | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "puesto"]` |
| CA-76 | `GET /empleados` · RN-32 · P-24 · HU-05-C9 | la API ha arrancado con Ana, Luis y Marta guardados, en ese orden | pido `GET /empleados?cargo=analista&cargo=soporte` | recibo 200 y el cuerpo es exactamente `[<Marta>]` |
| CA-77 | `GET /empleados` · RN-32 · P-25 · HU-05-C10 | la API ha arrancado con Ana, Luis y Marta guardados, en ese orden | pido `GET /empleados?activo=1` y `GET /empleados?activo=0` (un caso por valor) | recibo 200 y el cuerpo es exactamente `[<Ana>, <Luis>]` con `1` y `[<Marta>]` con `0` |

### Búsqueda de empleados por nombre

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), con los cambios que se
indican, y pido `GET /empleados` con los parámetros que se indican.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-244 | `GET /empleados` · RN-32, RN-33 · P-40 · HU-15-C1 | — | envío `nombre=lóp` | recibo 200 y el cuerpo es exactamente `[<Ana>]` |
| CA-245 | `GET /empleados` · RN-33 · HU-15-C2 | — | envío `nombre` `lopez`, `LÓPEZ` o `López` (un caso por valor) | recibo 200 y el cuerpo es exactamente `[<Ana>]` |
| CA-246 | `GET /empleados` · RN-33 · HU-15-C2 | Ana tiene `nombre="Eva Lopez"` | envío `nombre=lópez` | recibo 200 y el cuerpo es exactamente `[<Ana>]`, con `nombre="Eva Lopez"` |
| CA-247 | `GET /empleados` · RN-33 · P-44 · HU-15-C2, HU-15-C13 | Ana tiene el `nombre` con la `ó` compuesta o descompuesta (`o` y `U+0301`) | envío `nombre=lópez` con la `ó` escrita de la otra forma (un caso por combinación) | recibo 200 y el cuerpo es exactamente `[<Ana>]`, con el `nombre` tal como está guardado |
| CA-248 | `GET /empleados` · RN-32 · HU-15-C3 | Luis tiene `nombre="Juan López"` | envío `nombre=lopez&cargo=analista` | recibo 200 y el cuerpo es exactamente `[<Luis>]`, con `nombre="Juan López"` |
| CA-249 | `GET /empleados` · RN-32 · HU-15-C3 | Marta tiene `nombre="Marta López"` | envío `nombre=lopez&activo=true` | recibo 200 y el cuerpo es exactamente `[<Ana>]` |
| CA-250 | `GET /empleados` · RN-32 · HU-15-C4 | Marta tiene `nombre="Marta López"` | envío `nombre=lopez` | recibo 200 y el cuerpo es exactamente `[<Ana>, <Marta>]`, con Marta con `nombre="Marta López"` y `activo=false` |
| CA-251 | `GET /empleados` · RN-32 · HU-15-C5 | — | envío `nombre=garcía` | recibo 200 y el cuerpo es `[]` |
| CA-252 | `GET /empleados` · RN-32, RN-33 · P-01, P-23, P-44 · HU-15-C6, HU-15-C17 | — | envío `nombre` vacío, dos espacios, un tabulador o solo `U+0301` (un caso por valor) | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "nombre"]` |
| CA-253 | `GET /empleados` · RN-33 · HU-15-C7 | — | envío `nombre` con ` lopez `, con un espacio delante y otro detrás | recibo 200 y el cuerpo es exactamente `[<Ana>]` |
| CA-254 | `GET /empleados` · RN-33 · HU-15-C7 | — | envío `nombre` `ana lopez` o `lopez ana` (un caso por valor) | recibo 200 y el cuerpo es exactamente `[<Ana>]` con el primero y `[]` con el segundo |
| CA-255 | `GET /empleados` · RN-16, RN-32 · HU-15-C8 | los empleados guardados son Marta, con `nombre="Marta López"`, Luis y Ana, en ese orden | envío `nombre=lopez` | recibo 200 y el cuerpo es exactamente `[<Ana>, <Marta>]`, con Marta con `nombre="Marta López"` |
| CA-256 | `GET /empleados` · RN-32 · P-24 · HU-15-C9 | — | envío `nombre=perez&nombre=lopez` | recibo 200 y el cuerpo es exactamente `[<Ana>]` |
| CA-257 | `GET /empleados` · RN-32 · HU-15-C10 | — | no envío ningún parámetro, envío `cargo=analista` o envío `activo=false` (un caso por consulta) | recibo 200 y el cuerpo es exactamente `[<Ana>, <Luis>, <Marta>]`, `[<Luis>]` o `[<Marta>]`, respectivamente |
| CA-258 | `GET /empleados` · RN-32 · P-01, P-26 · HU-15-C10 | — | envío `nombre=lopez&puesto=analista` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "puesto"]` |
| CA-259 | `GET /empleados` · RN-33 · HU-15-C11 | Ana tiene `nombre="Eva Muñoz"` o `nombre="Luis Munoz"` | envío `nombre=munoz` con el primero y `nombre=muñoz` con el segundo (un caso por nombre) | recibo 200 y el cuerpo es exactamente `[<Ana>]`, con el `nombre` guardado |
| CA-260 | `GET /empleados` · RN-33 · HU-15-C12 | Ana tiene `nombre` `Juan Agüero`, `Rosa Aguero` o `Eva Françoise` | envío `nombre` `aguero`, `agüero` o `francoise`, respectivamente (un caso por nombre) | recibo 200 y el cuerpo es exactamente `[<Ana>]`, con el `nombre` guardado |
| CA-261 | `GET /empleados` · RN-33 · P-44 · HU-15-C2, HU-15-C12, HU-15-C14 | Ana tiene `nombre="Eva Sørensen"` o `nombre="Łukasz Gil"` | envío `nombre` `SØRENSEN` o `sorensen` con el primer nombre, o `lukasz` con el segundo (un caso por búsqueda) | recibo 200 y el cuerpo es exactamente `[<Ana>]`, con el `nombre` guardado, con `SØRENSEN` y `[]` con las otras dos |
| CA-279 | `GET /empleados` · RN-33 · P-44 · HU-15-C15 | Ana tiene `nombre="Eva Weiß"` o `nombre="Luis Weiss"` | envío `nombre=weiss` con el primero y `nombre=weiß` con el segundo (un caso por nombre) | recibo 200 y el cuerpo es exactamente `[<Ana>]`, con el `nombre` guardado |
| CA-280 | `GET /empleados` · RN-33 · P-44 · HU-15-C16 | Ana tiene el `nombre` guardado con dos espacios entre `Ana` y `López` | envío `nombre=ana lopez`, con un solo espacio | recibo 200 y el cuerpo es `[]` |
| CA-331 | `GET /empleados` · RN-33, RN-47 · HU-18-C10 | — | envío `nombre=ana%00`, donde `%00` es el carácter nulo ya codificado | recibo 200 y el cuerpo es `[]` |

### Actualización de un empleado

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), salvo que se
indique otra cosa.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-78 | `PUT /empleados/{id}` · RN-18 · P-27 · HU-06-C1, HU-06-C6, HU-06-C15 | — | actualizo a Ana con `cargo="manager"` y después pido `GET /empleados/1` | recibo 200 las dos veces y los dos cuerpos son exactamente el de Ana con `cargo="manager"` |
| CA-79 | `PUT /empleados/{id}` · RN-08, RN-41 · HU-06-C4 | — | actualizo a Ana con `cargo="manager"` | sin parar la API, el fichero de datos contiene exactamente `{"empleados": [<Ana>, <Luis>, <Marta>], "contratos": []}`, con Ana con `cargo="manager"` |
| CA-80 | `PUT /empleados/{id}` · RN-08, RN-36 · HU-06-C4, HU-17-C3 | he actualizado a Ana con `cargo="manager"` | paro la API, la vuelvo a arrancar y pido `GET /empleados/1` | recibo 200 y el cuerpo es exactamente el de Ana con `cargo="manager"` |
| CA-81 | `PUT /empleados/{id}` · RN-18 · P-01 · HU-06-C2 | — | actualizo a Ana con `email="ana-empresa"` o con `cargo="director"` (un caso por campo) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "<campo>"]` y Ana queda como estaba |
| CA-82 | `PUT /empleados/{id}` · RN-04, RN-18 · P-01 · HU-06-C7 | — | actualizo a Ana con `nombre=""` o con `nombre="   "` (un caso por valor) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "nombre"]` y Ana queda como estaba |
| CA-83 | `PUT /empleados/{id}` · RN-18 · P-01 · HU-06-C8 | — | actualizo a Ana sin `nombre`, sin `email`, sin `cargo` o sin `activo` (un caso por campo) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "<campo>"]` y Ana queda como estaba |
| CA-84 | `PUT /empleados/{id}` · RN-18 · P-01, P-29 · HU-06-C8, HU-06-C9, HU-06-C13 | — | actualizo a Ana con `activo` `"false"`, `0` o `null`, o a Marta con `activo` `"true"` o `1` (un caso por valor) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "activo"]` y el empleado queda como estaba |
| CA-85 | `PUT /empleados/{id}` · RN-18 · P-01 · HU-06-C3 | la API ha arrancado solo con Ana guardada | envío `PUT /empleados/2` con los datos de Eva y `activo=true`, y después pido `GET /empleados` | recibo 404 con `{"detail": "Empleado no encontrado"}`, el listado es exactamente `[<Ana>]` y el contenido del fichero es idéntico al de antes |
| CA-86 | `PUT /empleados/{id}` · P-01, P-28 · HU-06-C3, HU-06-C12 | — | envío `PUT /empleados/4` con los datos de Eva, `activo=true` y `email="ana@empresa.com"` | recibo 404 con `{"detail": "Empleado no encontrado"}` |
| CA-87 | `PUT /empleados/{id}` · P-01, P-28 · HU-06-C3, HU-06-C8, HU-06-C12 | — | envío `PUT /empleados/4` con los datos de Eva, sin `activo` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["body", "activo"]` |
| CA-88 | `PUT /empleados/{id}` · RN-02, RN-18 · P-01 · HU-06-C5 | — | actualizo a Ana con `email="LUIS@empresa.com"` o con `email="MARTA@empresa.com"` (un caso por email) | recibo 409 con `{"detail": "Ya existe un empleado con ese email"}` y Ana queda como estaba |
| CA-89 | `PUT /empleados/{id}` · RN-02 · P-02, P-27 · HU-06-C6 | — | actualizo a Ana con `email="ANA@empresa.com"` y `cargo="manager"` | recibo 200 y el cuerpo es exactamente el de Ana con `cargo="manager"`, con `email="ana@empresa.com"` |
| CA-90 | `PUT /empleados/{id}` · RN-02, RN-04 · P-02, P-03, P-27 · HU-06-C1 | — | actualizo a Ana con `nombre=" Ana Ruiz "` y `email="Ana.Ruiz@EMPRESA.com"` | recibo 200 y el cuerpo es exactamente el de Ana con `nombre="Ana Ruiz"` y `email="ana.ruiz@empresa.com"` |
| CA-91 | `PUT /empleados/{id}` · RN-18 · P-27 · HU-06-C9 | — | actualizo a Marta con `activo=true` o a Ana con `activo=false` (un caso por empleado), y después pido `GET /empleados/{id}` con su id | recibo 200 las dos veces y los dos cuerpos son exactamente el del empleado con el `activo` enviado |
| CA-92 | `PUT /empleados/{id}` · RN-05, RN-18 · P-27 · HU-06-C10 | — | actualizo a Ana con `cargo="manager"` y un campo `id=7` en el cuerpo, y después pido `GET /empleados/7` | recibo 200 con exactamente el cuerpo de Ana con `cargo="manager"` e `id=1`, y después 404 |
| CA-93 | `PUT /empleados/{id}` · RN-05 · P-04, P-27 · HU-06-C11 | — | actualizo a Ana con `cargo="manager"` y un campo desconocido `apodo="Anita"`, y después pido `GET /empleados/1` | recibo 200 las dos veces, los dos cuerpos son exactamente el de Ana con `cargo="manager"` y el fichero de datos no contiene `apodo` |
| CA-94 | `PUT /empleados/{id}` · RN-12, RN-18 · P-15 · HU-06-C4 | — | actualizo a Ana con `nombre="Ana \ud800"` | recibo 422, `detail` tiene un solo elemento, con exactamente los campos `loc`, `msg` y `type`, `loc` es `["body", "nombre"]` y Ana queda como estaba |
| CA-95 | `PUT /empleados/{id}` · RN-08, RN-44 · P-11 · HU-06-C4, HU-17-C4 | — | actualizo a Ana con `cargo="manager"` y el guardado falla | recibo 500 y Ana queda como estaba |
| CA-104 | `PUT /empleados/{id}` · RN-02, RN-18 · P-01, P-30 · HU-06-C14 | la API ha arrancado con Ana y Luis guardados, en ese orden, y Luis con `email="ana@empresa.com"` | actualizo a Ana con `cargo="manager"` | recibo 409 con `{"detail": "Ya existe un empleado con ese email"}` y Ana queda como estaba |
| CA-330 | `PUT /empleados/{id}` · RN-18, RN-47 · P-01 · HU-18-C10 | — | actualizo a Ana con `nombre="Ana\u0000López"` | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "nombre"]` y Ana queda como estaba |

### Baja de un empleado

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), salvo que se
indique otra cosa.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-96 | `DELETE /empleados/{id}` · RN-19 · P-27 · HU-07-C1, HU-07-C5 | — | envío `DELETE /empleados/1` y después pido `GET /empleados/1` | recibo 200 las dos veces y los dos cuerpos son exactamente el de Ana con `activo=false` |
| CA-97 | `DELETE /empleados/{id}` · RN-19 · P-08 · HU-07-C1 | la API ha arrancado solo con Ana guardada, con `nombre=" Ana López "` y `email="Ana@EMPRESA.com"` | envío `DELETE /empleados/1` | el fichero de datos contiene exactamente a Ana con ese mismo `nombre` y ese mismo `email`, y con `activo=false` |
| CA-98 | `DELETE /empleados/{id}` · RN-08, RN-41 · HU-07-C3 | — | envío `DELETE /empleados/1` | sin parar la API, el fichero de datos contiene exactamente `{"empleados": [<Ana>, <Luis>, <Marta>], "contratos": []}`, con Ana con `activo=false` |
| CA-99 | `DELETE /empleados/{id}` · RN-08, RN-36 · HU-07-C3, HU-17-C3 | he enviado `DELETE /empleados/1` | paro la API, la vuelvo a arrancar y pido `GET /empleados/1` | recibo 200 y el cuerpo es exactamente el de Ana con `activo=false` |
| CA-100 | `DELETE /empleados/{id}` · RN-19 · P-01 · HU-07-C2 | — | envío `DELETE /empleados/4` | recibo 404 con `{"detail": "Empleado no encontrado"}` y el contenido del fichero de datos es idéntico al de antes |
| CA-101 | `DELETE /empleados/{id}` · RN-19 · P-27 · HU-07-C4, HU-07-C5 | — | envío `DELETE /empleados/3` | recibo 200 y el cuerpo es exactamente el de Marta, con `activo=false` |
| CA-102 | `DELETE /empleados/{id}` · RN-08, RN-44 · P-11 · HU-07-C3, HU-17-C4 | — | envío `DELETE /empleados/1` y el guardado falla | recibo 500 y Ana queda como estaba |
| CA-103 | `DELETE /empleados/{id}` · P-05 · HU-07-C2 | — | envío `DELETE /empleados/abc` | recibo 422 |

### Registro de un contrato

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), y sin contratos,
salvo que se indique otra cosa.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-105 | `POST /empleados/{id}/contratos` · RN-21 · P-31 · HU-08-C1 | — | registro el temporal de Ana | recibo 201 y el cuerpo es exactamente el temporal de Ana, con `id_contrato=1` e `id_empleado=1` |
| CA-106 | `POST /empleados/{id}/contratos` · RN-22 · HU-08-C2 | — | registro el temporal de Ana con `tipo` `indefinido`, `temporal` o `prácticas` (un caso por tipo) | recibo 201 y el mismo `tipo` |
| CA-107 | `POST /empleados/{id}/contratos` · RN-08, RN-41 · HU-08-C7 | — | registro el temporal de Ana | sin parar la API, el fichero de datos contiene exactamente `{"empleados": [<Ana>, <Luis>, <Marta>], "contratos": [<Temporal de Ana>]}` |
| CA-108 | `POST /empleados/{id}/contratos` · RN-08, RN-36 · HU-08-C7, HU-17-C3 | he registrado el temporal de Ana | paro la API, la vuelvo a arrancar y registro el indefinido de Luis | recibo 201 con `id_contrato=2` y la lista `contratos` del fichero es exactamente `[<Temporal de Ana>, <Indefinido de Luis>]` |
| CA-109 | `POST /empleados/{id}/contratos` · RN-21, RN-23 · HU-08-C3, HU-08-C9, HU-08-C16 | — | registro el temporal de Ana, el indefinido de Luis y las prácticas de Ana, en ese orden | recibo 201 las tres veces y los cuerpos son exactamente esos tres contratos, con `id_contrato` 1, 2 y 3 |
| CA-110 | `POST /empleados/{id}/contratos` · RN-21 · HU-08-C9 | la API ha arrancado también con dos contratos guardados, en este orden: el temporal de Ana con `id_contrato=5` y el indefinido de Luis | registro otra vez el indefinido de Luis | recibo 201 con `id_contrato=6` |
| CA-111 | `POST /empleados/{id}/contratos` · RN-23 · P-31 · HU-08-C4, HU-08-C21 | — | envío `POST /empleados/4/contratos` con los datos del temporal de Ana | recibo 404 con `{"detail": "Empleado no encontrado"}` y no se guarda ningún contrato |
| CA-112 | `POST /empleados/{id}/contratos` · RN-23 · P-31 · HU-08-C15, HU-08-C21 | — | registro el temporal de Marta | recibo 409 con `{"detail": "El empleado está de baja"}` y no se guarda ningún contrato |
| CA-113 | `POST /empleados/{id}/contratos` · P-32 · HU-08-C4, HU-08-C5, HU-08-C15, HU-08-C22 | — | envío a `/empleados/4/contratos` o a `/empleados/3/contratos` los datos del temporal de Ana con `tipo="becario"` (un caso por ruta) | recibo 422, `detail` tiene un solo elemento y su `loc` es `["body", "tipo"]` |
| CA-114 | `POST /empleados/{id}/contratos` · RN-22, RN-23 · HU-08-C5, HU-08-C17 | — | registro el temporal de Ana con `tipo="becario"` o `tipo="practicas"` (un caso por valor) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "tipo"]` y no se guarda ningún contrato |
| CA-115 | `POST /empleados/{id}/contratos` · RN-22, RN-23 · HU-08-C6 | — | registro el temporal de Ana sin `fecha_inicio`, sin `salario_anual` o sin `tipo` (un caso por campo) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "<campo>"]` y no se guarda ningún contrato |
| CA-116 | `POST /empleados/{id}/contratos` · RN-22, RN-23 · HU-08-C6 | — | registro el temporal de Ana con `fecha_inicio` o `fecha_fin` `"2026-02-30"` (un caso por campo) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "<campo>"]` y no se guarda ningún contrato |
| CA-117 | `POST /empleados/{id}/contratos` · RN-22, RN-23 · P-34 · HU-08-C6, HU-08-C26 | — | registro el temporal de Ana con `fecha_inicio` o `fecha_fin` `1782777600`, `"1782777600"` o `"2026-06-30T00:00:00"` (un caso por campo y valor) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "<campo>"]` y no se guarda ningún contrato |
| CA-118 | `POST /empleados/{id}/contratos` · RN-22, RN-23 · P-33 · HU-08-C10, HU-08-C25 | — | registro el temporal de Ana o las prácticas de Ana, sin `fecha_fin` o con `fecha_fin` `null` (un caso por contrato y forma) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "fecha_fin"]` y no se guarda ningún contrato |
| CA-119 | `POST /empleados/{id}/contratos` · RN-22 · P-33 · HU-08-C11, HU-08-C24, HU-08-C25 | — | registro el indefinido de Luis sin `fecha_fin` o con `fecha_fin` `null` (un caso por forma) | recibo 201 y el cuerpo es exactamente el indefinido de Luis con `id_contrato=1`, con `fecha_fin` presente y a `null` |
| CA-120 | `POST /empleados/{id}/contratos` · RN-22 · HU-08-C11 | — | registro el indefinido de Luis con `fecha_fin="2027-08-31"` | recibo 201 y el cuerpo es exactamente el indefinido de Luis con `id_contrato=1` y `fecha_fin="2027-08-31"` |
| CA-121 | `POST /empleados/{id}/contratos` · RN-22, RN-23 · HU-08-C12 | — | registro el temporal de Ana con `fecha_inicio="2026-06-30"` y `fecha_fin="2026-01-01"`, con `tipo` `temporal` o `indefinido` (un caso por tipo) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "fecha_fin"]` y no se guarda ningún contrato |
| CA-122 | `POST /empleados/{id}/contratos` · RN-22 · HU-08-C13 | — | registro el temporal de Ana con `fecha_fin="2026-01-01"` | recibo 201 con `fecha_inicio` y `fecha_fin` `"2026-01-01"` |
| CA-123 | `POST /empleados/{id}/contratos` · RN-22, RN-23 · HU-08-C14 | — | registro el temporal de Ana con `salario_anual` `0` o `-1` (un caso por valor) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "salario_anual"]` y no se guarda ningún contrato |
| CA-124 | `POST /empleados/{id}/contratos` · RN-14, RN-22, RN-23 · P-15, P-35 · HU-08-C14, HU-08-C27 | — | registro el temporal de Ana con `salario_anual` `NaN`, `Infinity` o `1e999` (un caso por valor) | recibo 422, `detail` tiene un solo elemento, con exactamente los campos `loc`, `msg` y `type`, `loc` es `["body", "salario_anual"]` y no se guarda ningún contrato |
| CA-125 | `POST /empleados/{id}/contratos` · RN-22, RN-23 · P-35 · HU-08-C6, HU-08-C27 | — | registro el temporal de Ana con `salario_anual` `"24000.5"`, `true` o `null` (un caso por valor) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "salario_anual"]` y no se guarda ningún contrato |
| CA-126 | `POST /empleados/{id}/contratos` · RN-22 · P-35 · HU-08-C1, HU-08-C28 | — | registro el temporal de Ana con `salario_anual=24000.555` | recibo 201 con `salario_anual=24000.555` |
| CA-127 | `POST /empleados/{id}/contratos` · RN-21, RN-23 · HU-08-C18 | — | registro el temporal de Ana con un campo `id_contrato=50` en el cuerpo | recibo 201 con `id_contrato=1` |
| CA-128 | `POST /empleados/{id}/contratos` · RN-21, RN-23 · HU-08-C19 | — | registro el temporal de Ana con un campo `id_empleado=2` en el cuerpo | recibo 201, el cuerpo es exactamente el temporal de Ana, con `id_empleado=1`, y la lista `contratos` del fichero es exactamente `[<Temporal de Ana>]` |
| CA-129 | `POST /empleados/{id}/contratos` · RN-23 · HU-08-C20 | — | registro el temporal de Ana con un campo desconocido `departamento="Ventas"` | recibo 201, el cuerpo es exactamente el temporal de Ana y la lista `contratos` del fichero es exactamente `[<Temporal de Ana>]` |
| CA-130 | `POST /empleados/{id}/contratos` · RN-12, RN-23 · P-15 · HU-08-C5, HU-08-C6 | — | registro el temporal de Ana con `tipo="temporal\ud800"` o con `fecha_inicio="2026-01-01\ud800"` (un caso por campo) | recibo 422, `detail` tiene un solo elemento, con exactamente los campos `loc`, `msg` y `type`, `loc` es `["body", "<campo>"]` y no se guarda ningún contrato |
| CA-131 | `POST /empleados/{id}/contratos` · RN-08, RN-44 · P-11 · HU-08-C7, HU-17-C4, HU-17-C5 | — | registro el temporal de Ana y el guardado falla; después lo registro otra vez sin que falle | la primera vez recibo 500 y no se guarda ningún contrato; la segunda, 201 con `id_contrato=1`, y la lista `contratos` del fichero es exactamente `[<Temporal de Ana>]` |
| CA-132 | `POST /empleados/{id}/contratos` · P-05 · HU-08-C4 | — | envío `POST /empleados/abc/contratos` con los datos del temporal de Ana | recibo 422 |
| CA-162 | `POST /empleados/{id}/contratos` · RN-22, RN-23 · P-32 · HU-08-C23 | — | registro el temporal de Ana con `tipo="becario"` y `salario_anual=0` | recibo 422, `detail` tiene exactamente dos elementos, con `loc` `["body", "tipo"]` y `["body", "salario_anual"]`, en cualquier orden, y no se guarda ningún contrato |
| CA-163 | `POST /empleados/{id}/contratos` · RN-22, RN-23 · P-32 · HU-08-C23 | — | registro el temporal de Ana con `tipo="becario"` y sin `fecha_fin` | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "tipo"]` y no se guarda ningún contrato |
| CA-164 | `POST /empleados/{id}/contratos` · RN-22 · P-35 · HU-08-C29 | — | registro el temporal de Ana con `salario_anual=5000000` | recibo 201 con `salario_anual=5000000` |

### Conservación de los contratos

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), y con el temporal de
Ana y el indefinido de Luis, en ese orden.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-133 | `POST /empleados` · RN-08, RN-41 · HU-08-C7 | — | doy de alta a Eva | recibo 201 y la lista `contratos` del fichero es exactamente `[<Temporal de Ana>, <Indefinido de Luis>]` |
| CA-134 | `PUT /empleados/{id}` · RN-08, RN-41 · HU-08-C7 | — | actualizo a Ana con `cargo="manager"` | recibo 200 y la lista `contratos` del fichero es exactamente `[<Temporal de Ana>, <Indefinido de Luis>]` |
| CA-135 | `DELETE /empleados/{id}` · RN-08, RN-41 · P-38 · HU-08-C7, HU-08-C31 | — | envío `DELETE /empleados/1` | recibo 200 y la lista `contratos` del fichero es exactamente `[<Temporal de Ana>, <Indefinido de Luis>]` |

### Listado de los contratos de un empleado

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), y sin contratos,
salvo que se indique otra cosa.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-140 | `GET /empleados/{id}/contratos` · RN-29 · HU-09-C1 | he registrado el temporal de Ana, el indefinido de Luis y las prácticas de Ana, en ese orden | pido `GET /empleados/1/contratos` | recibo 200 y el cuerpo es exactamente `[<Temporal de Ana>, <Prácticas de Ana>]` |
| CA-141 | `GET /empleados/{id}/contratos` · RN-29, RN-41 · HU-09-C2 | — | pido `GET /empleados/1/contratos` | recibo 200 y el cuerpo es `[]` |
| CA-142 | `GET /empleados/{id}/contratos` · P-01, P-36 · HU-09-C3, HU-09-C6 | — | pido `GET /empleados/4/contratos` | recibo 404 con `{"detail": "Empleado no encontrado"}` |
| CA-143 | `GET /empleados/{id}/contratos` · RN-29, RN-36 · HU-09-C4 | la API ha arrancado también con tres contratos guardados, en este orden: las prácticas de Ana, el temporal de Ana y el indefinido de Luis con `id_empleado=1` | pido `GET /empleados/1/contratos` | recibo 200 y el cuerpo es exactamente la lista de esos tres contratos en el orden 1, 2, 3 de `id_contrato` |
| CA-144 | `GET /empleados/{id}/contratos` · RN-29 · HU-09-C5 | — | pido `GET /empleados/1/contratos?tipo=temporal` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "tipo"]` |
| CA-145 | `GET /empleados/{id}/contratos` · P-36 · HU-09-C3, HU-09-C5, HU-09-C6 | — | pido `GET /empleados/4/contratos?tipo=temporal` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "tipo"]` |
| CA-146 | `GET /empleados/{id}/contratos` · RN-29, RN-41 · P-38 · HU-08-C31, HU-09-C1 | la API ha arrancado también con el temporal de Marta guardado | pido `GET /empleados/3/contratos` | recibo 200 y el cuerpo es exactamente `[<Temporal de Marta>]` |

### Contratos vencidos

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), y con los contratos
que se indican, en ese orden. Hoy es 2026-10-01, salvo que se indique otra cosa.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-147 | `GET /empleados/{id}/contratos` · RN-30 · HU-10-C1 | el temporal de Ana con `fecha_inicio="2025-01-01"` y `fecha_fin="2025-10-01"`, y las prácticas de Ana con `fecha_fin="2027-10-01"` | pido `GET /empleados/1/contratos?vencidos=true` | recibo 200 y el cuerpo es exactamente la lista con el primero |
| CA-148 | `GET /empleados/{id}/contratos` · RN-29, RN-30 · HU-10-C2 | las prácticas de Ana | pido `GET /empleados/1/contratos?vencidos=true` | recibo 200 y el cuerpo es `[]` |
| CA-149 | `GET /empleados/{id}/contratos` · P-01 · HU-10-C3 | ningún contrato | pido `GET /empleados/4/contratos?vencidos=true` | recibo 404 con `{"detail": "Empleado no encontrado"}` |
| CA-150 | `GET /empleados/{id}/contratos` · RN-30 · HU-10-C4 | hoy es 2026-07-01; el temporal de Ana, que terminó ayer, y las prácticas de Ana con `fecha_fin="2026-07-01"`, que terminan hoy | pido `GET /empleados/1/contratos?vencidos=true` | recibo 200 y el cuerpo es exactamente `[<Temporal de Ana>]` |
| CA-151 | `GET /empleados/{id}/contratos` · RN-30 · P-37 · HU-10-C4, HU-10-C11 | hoy es 2026-06-30 cuando arranca la API; el temporal de Ana | pido `GET /empleados/1/contratos?vencidos=true` y lo repito, sin parar la API, cuando hoy ya es 2026-07-01 | recibo 200 las dos veces, primero con `[]` y después con exactamente `[<Temporal de Ana>]` |
| CA-152 | `storage.hoy()` · P-37 · HU-10-C4, HU-10-C11 | `storage.hoy` no se ha sustituido | se llama a `storage.hoy()` | devuelve la fecha local del equipo: no es anterior a `date.today()` tomada justo antes ni posterior a la tomada justo después |
| CA-153 | `GET /empleados/{id}/contratos` · RN-30 · HU-10-C5 | el indefinido de Luis | pido `GET /empleados/2/contratos?vencidos=true` | recibo 200 y el cuerpo es `[]` |
| CA-154 | `GET /empleados/{id}/contratos` · RN-30 · HU-10-C6 | el temporal de Ana, el indefinido de Luis con `id_empleado=1` y las prácticas de Ana | pido `GET /empleados/1/contratos?vencidos=false` | recibo 200 y el cuerpo es exactamente la lista con los dos últimos, en ese orden |
| CA-155 | `GET /empleados/{id}/contratos` · RN-29 · HU-10-C6 | los mismos contratos que en CA-154 | pido `GET /empleados/1/contratos` | recibo 200 y el cuerpo es exactamente la lista con los tres, en ese orden |
| CA-156 | `GET /empleados/{id}/contratos` · RN-29, RN-30 · HU-10-C7 | las prácticas de Ana con `fecha_fin="2026-09-30"`, el indefinido de Luis con `id_empleado=1` y el temporal de Ana | pido `GET /empleados/1/contratos?vencidos=true` | recibo 200 y el cuerpo es exactamente la lista con el temporal de Ana y las prácticas de Ana guardadas, en ese orden (`id_contrato` 1 y 3) |
| CA-157 | `GET /empleados/{id}/contratos` · RN-29 · HU-10-C8 | el temporal de Ana | pido `GET /empleados/1/contratos?vencidos=true&tipo=temporal` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "tipo"]` |
| CA-158 | `GET /empleados/{id}/contratos` · P-39 · HU-10-C9, HU-10-C12 | el temporal de Ana | pido `GET /empleados/1/contratos?vencidos=quizás` y `GET /empleados/1/contratos?vencidos=` (un caso por valor) | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "vencidos"]` |
| CA-159 | `GET /empleados/{id}/contratos` · RN-30 · P-39 · HU-10-C6, HU-10-C13 | el temporal de Ana y las prácticas de Ana | pido `GET /empleados/1/contratos?vencidos=true&vencidos=false` | recibo 200 y el cuerpo es exactamente `[<Prácticas de Ana>]` |
| CA-160 | `GET /empleados/{id}/contratos` · RN-30 · P-39 · HU-10-C1, HU-10-C6, HU-10-C14 | el temporal de Ana y las prácticas de Ana | pido `GET /empleados/1/contratos?vencidos=1` y `GET /empleados/1/contratos?vencidos=0` (un caso por valor) | recibo 200 y el cuerpo es exactamente `[<Temporal de Ana>]` con `1` y `[<Prácticas de Ana>]` con `0` |
| CA-161 | `GET /empleados/{id}/contratos` · RN-29, RN-30 · HU-10-C1 | el temporal de Marta, que está de baja | pido `GET /empleados/3/contratos?vencidos=true` | recibo 200 y el cuerpo es exactamente `[<Temporal de Marta>]` |
| CA-165 | `GET /empleados/{id}/contratos` · P-36 · HU-10-C10 | ningún contrato | pido `GET /empleados/4/contratos?vencidos=quizás` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "vencidos"]` |

### Consulta de un contrato

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), y con los cuatro contratos
de ejemplo, en el orden de la tabla.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-168 | `GET /contratos/{id_contrato}` · P-40, P-41 · HU-11-C1 | — | pido `GET /contratos/1` | recibo 200 y el cuerpo es exactamente el temporal de Ana |
| CA-169 | `GET /contratos/{id_contrato}` · P-05, P-41 · HU-11-C2, HU-11-C5, HU-11-C7 | — | pido `GET /contratos/5`, `GET /contratos/0` o `GET /contratos/-1` (un caso por id) | recibo 404 con `{"detail": "Contrato no encontrado"}` |
| CA-170 | `GET /contratos/{id_contrato}` · HU-11-C3 | — | pido `GET /contratos/4` | recibo 200 y el cuerpo es exactamente el temporal de Marta |
| CA-171 | `GET /contratos/{id_contrato}` · P-33 · HU-11-C4 | — | pido `GET /contratos/2` | recibo 200 y el cuerpo es exactamente el indefinido de Luis, con `fecha_fin` presente y a `null` |
| CA-172 | `GET /contratos/{id_contrato}` · P-05 · HU-11-C2, HU-11-C7 | — | pido `GET /contratos/abc` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["path", "id_contrato"]` |
| CA-278 | `GET /contratos/{id_contrato}` · P-40 · HU-11-C6 | — | pido `GET /contratos/1?tipo=temporal` | recibo 200 y el cuerpo es exactamente el temporal de Ana |

### Corrección de un contrato

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), y con los cuatro contratos
de ejemplo, en el orden de la tabla, salvo que se indique otra cosa.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-173 | `PUT /contratos/{id_contrato}` · RN-26 · P-41 · HU-12-C1 | — | corrijo el temporal de Ana con `salario_anual=26000` y después pido `GET /contratos/1` | recibo 200 las dos veces y los dos cuerpos son exactamente el temporal de Ana con `salario_anual=26000` |
| CA-174 | `PUT /contratos/{id_contrato}` · RN-26 · HU-12-C2 | — | corrijo el temporal de Ana con `fecha_inicio="2026-02-01"`, `fecha_fin="2026-08-31"`, `salario_anual=26000.555` y `tipo="prácticas"` | recibo 200 y el cuerpo es exactamente el contrato 1 de Ana (`id_empleado=1`) con esos cuatro datos |
| CA-175 | `PUT /contratos/{id_contrato}` · RN-08, RN-41 · HU-12-C1, HU-12-C6 | — | corrijo el temporal de Ana con `salario_anual=26000` | sin parar la API, el fichero de datos contiene exactamente a los mismos tres empleados y los mismos cuatro contratos, en el mismo orden, con el primero con `salario_anual=26000` |
| CA-176 | `PUT /contratos/{id_contrato}` · RN-08, RN-36 · HU-12-C6, HU-17-C3 | he corregido el temporal de Ana con `salario_anual=26000` | paro la API, la vuelvo a arrancar y pido `GET /contratos/1` | recibo 200 y el cuerpo es exactamente el temporal de Ana con `salario_anual=26000` |
| CA-177 | `PUT /contratos/{id_contrato}` · RN-22, RN-26 · HU-12-C2 | — | corrijo el temporal de Ana sin `fecha_inicio`, sin `salario_anual` o sin `tipo` (un caso por campo) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "<campo>"]` y el contrato queda como estaba |
| CA-178 | `PUT /contratos/{id_contrato}` · RN-22, RN-26 · HU-12-C3 | — | corrijo el temporal de Ana con `tipo` `"becario"` o `"practicas"`, con `salario_anual` `0` o `-1`, o con `fecha_inicio` o `fecha_fin` `"2026-02-30"` (un caso por campo y valor) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "<campo>"]` y el contrato queda como estaba |
| CA-179 | `PUT /contratos/{id_contrato}` · RN-22, RN-26 · P-33 · HU-12-C3 | — | corrijo el temporal de Ana con `fecha_fin="2025-12-31"`, sin `fecha_fin` o con `fecha_fin` `null` (un caso por forma) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "fecha_fin"]` y el contrato queda como estaba |
| CA-180 | `PUT /contratos/{id_contrato}` · RN-22, RN-26 · P-34, P-35 · HU-12-C3 | — | corrijo el temporal de Ana con `fecha_fin` `1782777600` o `"2026-06-30T00:00:00"`, o con `salario_anual` `"24000.5"`, `true` o `null` (un caso por campo y valor) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "<campo>"]` y el contrato queda como estaba |
| CA-181 | `PUT /contratos/{id_contrato}` · RN-12, RN-14, RN-26 · P-15 · HU-12-C3 | — | corrijo el temporal de Ana con `salario_anual` `NaN` o con `tipo="temporal\ud800"` (un caso por campo) | recibo 422, `detail` tiene un solo elemento, con exactamente los campos `loc`, `msg` y `type`, `loc` es `["body", "<campo>"]` y el contrato queda como estaba |
| CA-182 | `PUT /contratos/{id_contrato}` · RN-14, RN-26 · P-16, P-41 · HU-12-C3, HU-12-C9 | — | envío `PUT /contratos/5` con el cuerpo `{"tipo":"\xff"}` | recibo 400 con `{"detail": "There was an error parsing the body"}` |
| CA-183 | `PUT /contratos/{id_contrato}` · RN-26 · P-33 · HU-12-C4 | — | corrijo el temporal de Ana con `tipo="indefinido"`, sin `fecha_fin` o con `fecha_fin` `null` (un caso por forma), y después pido `GET /contratos/1` | recibo 200 las dos veces y los dos cuerpos son exactamente el temporal de Ana con `tipo="indefinido"` y `fecha_fin` presente y a `null` |
| CA-184 | `PUT /contratos/{id_contrato}` · RN-26 · P-41 · HU-12-C5, HU-12-C12 | — | envío `PUT /contratos/5` con los datos del temporal de Ana y después pido `GET /contratos/5` | recibo 404 con `{"detail": "Contrato no encontrado"}` las dos veces y el contenido del fichero de datos es idéntico al de antes |
| CA-185 | `PUT /contratos/{id_contrato}` · RN-22, RN-26 · P-41 · HU-12-C9 | — | envío `PUT /contratos/5` con los datos del temporal de Ana, `tipo="becario"` y `salario_anual=0` | recibo 422 y `detail` tiene exactamente dos elementos, con `loc` `["body", "tipo"]` y `["body", "salario_anual"]`, en cualquier orden |
| CA-186 | `PUT /contratos/{id_contrato}` · RN-21, RN-26 · HU-12-C7 | — | corrijo el temporal de Ana con `salario_anual=26000` y los campos `id_contrato=50` e `id_empleado=2` en el cuerpo, y después pido `GET /contratos/50` | recibo 200 con exactamente el temporal de Ana con `salario_anual=26000`, con `id_contrato=1` e `id_empleado=1`, y después 404 |
| CA-187 | `PUT /contratos/{id_contrato}` · RN-26 · P-04 · HU-12-C8 | — | corrijo el temporal de Ana con `salario_anual=26000` y un campo desconocido `departamento="Ventas"` | recibo 200, el cuerpo es exactamente el temporal de Ana con `salario_anual=26000` y el fichero de datos no contiene `departamento` |
| CA-188 | `PUT /contratos/{id_contrato}` · RN-26 · HU-12-C10 | la API ha arrancado con el temporal de Ana y con las prácticas de Ana con `fecha_inicio="2026-07-01"`, que no se solapan | corrijo las prácticas de Ana con `fecha_inicio="2026-03-01"` | recibo 200 y el cuerpo es exactamente las prácticas de Ana |
| CA-189 | `PUT /contratos/{id_contrato}` · RN-26 · HU-12-C11 | — | corrijo el temporal de Marta con `salario_anual=22000` y después pido `GET /empleados/3` | recibo 200 con exactamente el temporal de Marta con `salario_anual=22000`, y después 200 con exactamente Marta, con `activo=false` |
| CA-190 | `PUT /contratos/{id_contrato}` · RN-08, RN-44 · P-11 · HU-12-C6, HU-12-C14, HU-17-C4 | — | corrijo el temporal de Ana con `salario_anual=26000` y el guardado falla | recibo 500 y el contrato queda como estaba |
| CA-191 | `PUT /contratos/{id_contrato}` · P-05 · HU-12-C5, HU-12-C13 | — | envío `PUT /contratos/abc` con los datos del temporal de Ana | recibo 422, `detail` tiene un solo elemento y su `loc` es `["path", "id_contrato"]` |

### Anulación de un contrato

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), y con los cuatro contratos
de ejemplo, en el orden de la tabla, salvo que se indique otra cosa.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-192 | `DELETE /contratos/{id_contrato}` · RN-27 · P-40, P-41 · HU-13-C1, HU-13-C9 | — | anulo el temporal de Ana y después pido `GET /contratos/1` | recibo 200 las dos veces y los dos cuerpos son exactamente el temporal de Ana, anulado |
| CA-193 | `DELETE /contratos/{id_contrato}` · RN-08, RN-27, RN-41 · HU-13-C1, HU-13-C14 | — | anulo el temporal de Ana | sin parar la API, el fichero de datos contiene exactamente a los mismos tres empleados y los mismos cuatro contratos, en el mismo orden, con el primero anulado y los demás sin `anulado` |
| CA-194 | `DELETE /contratos/{id_contrato}` · RN-08, RN-27, RN-36 · HU-13-C3, HU-17-C3 | he anulado el temporal de Ana | paro la API, la vuelvo a arrancar y pido `GET /contratos/1` | recibo 200 y el cuerpo es exactamente el temporal de Ana, anulado |
| CA-195 | `DELETE /contratos/{id_contrato}` · RN-27 · P-41 · HU-13-C2, HU-13-C24 | — | envío `DELETE /contratos/5` | recibo 404 con `{"detail": "Contrato no encontrado"}` y el contenido del fichero de datos es idéntico al de antes |
| CA-196 | `DELETE /contratos/{id_contrato}` · RN-27 · HU-13-C4 | he anulado el temporal de Ana | lo anulo otra vez y después pido `GET /contratos/1` | recibo 200 las dos veces y los dos cuerpos son exactamente el temporal de Ana, anulado |
| CA-197 | `POST /empleados/{id}/contratos` · RN-21, RN-27 · HU-13-C5 | la API ha arrancado con el temporal de Ana y el indefinido de Luis, y he anulado el indefinido de Luis | registro las prácticas de Ana | recibo 201 con `id_contrato=3` |
| CA-198 | `DELETE /contratos/{id_contrato}` · RN-27 · HU-13-C15 | — | anulo el temporal de Marta y después pido `GET /empleados/3` | recibo 200 con exactamente el temporal de Marta, anulado, y después 200 con exactamente Marta, con `activo=false` |
| CA-199 | `DELETE /contratos/{id_contrato}` · RN-08, RN-44 · P-11 · HU-13-C3, HU-13-C27, HU-17-C4 | — | anulo el temporal de Ana y el guardado falla | recibo 500 y el contrato queda como estaba |
| CA-200 | `DELETE /contratos/{id_contrato}` · P-05 · HU-13-C2, HU-13-C28 | — | envío `DELETE /contratos/abc` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["path", "id_contrato"]` |
| CA-201 | `PUT /contratos/{id_contrato}` · RN-26 · P-41 · HU-13-C16, HU-13-C24 | he anulado el temporal de Ana | corrijo el temporal de Ana con `salario_anual=26000` | recibo 409 con `{"detail": "El contrato está anulado"}` y el contrato queda como estaba, anulado |
| CA-202 | `PUT /contratos/{id_contrato}` · RN-26 · P-41 · HU-13-C17 | he anulado el temporal de Ana | corrijo el temporal de Ana con `salario_anual=0` | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "salario_anual"]` y el contrato queda como estaba, anulado |
| CA-203 | `PUT /contratos/{id_contrato}` · RN-26, RN-27 · P-41 · HU-13-C18, HU-13-C24 | he anulado el temporal de Ana | corrijo el temporal de Ana con un campo `anulado=false` en el cuerpo | recibo 409 con `{"detail": "El contrato está anulado"}` y el contrato queda como estaba, anulado |
| CA-204 | `PUT /contratos/{id_contrato}` · RN-26, RN-27 · HU-13-C14, HU-13-C19, HU-13-C29 | — | corrijo las prácticas de Ana con `salario_anual=19000` y un campo `anulado` `true` o `"quizás"` en el cuerpo (un caso por valor), y después pido `GET /contratos/3` | recibo 200 las dos veces, los dos cuerpos son exactamente las prácticas de Ana con `salario_anual=19000`, sin `anulado`, y en la base de datos ningún contrato está anulado: la columna `anulado` es falsa en los cuatro |
| CA-205 | `POST /empleados/{id}/contratos` · RN-23, RN-27 · HU-13-C13, HU-13-C14, HU-13-C29 | la API ha arrancado sin contratos | registro el temporal de Ana con un campo `anulado` `true` o `"quizás"` en el cuerpo (un caso por valor) | recibo 201, el cuerpo es exactamente el temporal de Ana, sin `anulado`, y la lista `contratos` del fichero es exactamente `[<Temporal de Ana>]` |
| CA-206 | `GET /contratos/{id_contrato}` · RN-27, RN-36, RN-41 · HU-13-C9 | la API ha arrancado con el temporal de Ana, anulado | pido `GET /contratos/1` | recibo 200 y el cuerpo es exactamente el temporal de Ana, anulado |
| CA-207 | `POST /empleados`, `PUT` y `DELETE /empleados/{id}` · RN-08, RN-41 · HU-13-C1, HU-13-C3, HU-13-C26 | la API ha arrancado con el temporal de Ana, anulado, y el indefinido de Luis, en ese orden | doy de alta a Eva, actualizo a Ana con `cargo="manager"` o envío `DELETE /empleados/1` (un caso por petición) | la petición se acepta y la lista `contratos` del fichero es exactamente `[<Temporal de Ana, anulado>, <Indefinido de Luis>]` |
| CA-208 | `POST /empleados/{id}/contratos`, `PUT` y `DELETE /contratos/{id_contrato}` · RN-08, RN-41 · HU-13-C1, HU-13-C3, HU-13-C26 | la API ha arrancado con el temporal de Ana, anulado, y el indefinido de Luis, en ese orden | registro las prácticas de Ana, corrijo el indefinido de Luis con `salario_anual=31000` o anulo el indefinido de Luis (un caso por petición) | la petición se acepta y el primer contrato del fichero es exactamente el temporal de Ana, anulado |

### Contratos anulados en el listado de un empleado

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), y con los contratos que se
indican, en ese orden. Hoy es 2026-10-01.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-209 | `GET /empleados/{id}/contratos` · RN-29, RN-30 · HU-13-C6 | el temporal de Ana, anulado | pido `GET /empleados/1/contratos` sin filtro, con `vencidos=true` o con `vencidos=false` (un caso por consulta) | recibo 200 y el cuerpo es `[]` |
| CA-210 | `GET /empleados/{id}/contratos` · RN-29 · P-40 · HU-13-C7 | el temporal de Ana, anulado, y las prácticas de Ana | pido `GET /empleados/1/contratos?anulados=true` | recibo 200 y el cuerpo es exactamente `[<Temporal de Ana, anulado>]` |
| CA-211 | `GET /empleados/{id}/contratos` · RN-29 · HU-13-C7, HU-13-C14 | los mismos contratos que en CA-210 | pido `GET /empleados/1/contratos` con `anulados=false` o sin filtro (un caso por consulta) | recibo 200 y el cuerpo es exactamente `[<Prácticas de Ana>]` |
| CA-212 | `GET /empleados/{id}/contratos` · RN-29, RN-30 · HU-13-C8 | el temporal de Ana y las prácticas de Ana | pido `GET /empleados/1/contratos` sin filtro, con `vencidos=true` o con `vencidos=false` (un caso por consulta) | recibo 200 y el cuerpo es exactamente `[<Temporal de Ana>, <Prácticas de Ana>]`, `[<Temporal de Ana>]` o `[<Prácticas de Ana>]`, respectivamente |
| CA-213 | `GET /empleados/{id}/contratos` · RN-29, RN-30 · HU-13-C6, HU-13-C20 | el temporal de Ana, anulado; el indefinido de Luis con `id_empleado=1`, anulado, y las prácticas de Ana con `fecha_fin="2026-09-30"` | pido `GET /empleados/1/contratos` con `anulados=true&vencidos=true`, con `anulados=true&vencidos=false`, con `vencidos=true` o con `vencidos=false` (un caso por consulta) | recibo 200 y el cuerpo es exactamente: con `anulados=true&vencidos=true`, la lista con el primer contrato; con `anulados=true&vencidos=false`, la lista con el segundo; con `vencidos=true`, la lista con el tercero, y con `vencidos=false`, `[]`. Los contratos recibidos son exactamente los guardados, con `anulado` solo en los dos primeros |
| CA-214 | `GET /empleados/{id}/contratos` · RN-29 · P-39 · HU-13-C12 | el temporal de Ana | pido `GET /empleados/1/contratos` con `anulados=quizás` o con `anulados=` (un caso por valor) | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "anulados"]` |
| CA-215 | `GET /empleados/{id}/contratos` · RN-29 · P-39 · HU-13-C12 | los mismos contratos que en CA-210 | pido `GET /empleados/1/contratos?anulados=true&anulados=false` | recibo 200 y el cuerpo es exactamente `[<Prácticas de Ana>]` |
| CA-216 | `GET /empleados/{id}/contratos` · RN-29 · P-39 · HU-13-C21 | los mismos contratos que en CA-210 | pido `GET /empleados/1/contratos` con `anulados=1` o con `anulados=0` (un caso por valor) | recibo 200 y el cuerpo es exactamente `[<Temporal de Ana, anulado>]` con `1` y `[<Prácticas de Ana>]` con `0` |
| CA-217 | `GET /empleados/{id}/contratos` · P-36 · HU-13-C22 | ningún contrato | pido `GET /empleados/4/contratos?anulados=quizás` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "anulados"]` |
| CA-218 | `GET /empleados/{id}/contratos` · RN-29 · P-26 · HU-09-C5, HU-13-C7 | el temporal de Ana | pido `GET /empleados/1/contratos?anulados=true&tipo=temporal` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "tipo"]` |

### Contratos que terminan entre dos fechas

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), y con el temporal de Ana,
que termina el 2026-06-30, y el temporal de Luis, que termina el 2026-12-31, en ese orden, salvo que se indique otra
cosa. Pido `GET /contratos` con los parámetros que se indican.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-225 | `GET /contratos` · RN-31 · P-40 · HU-14-C1 | — | envío `fin_desde=2026-06-01&fin_hasta=2026-07-31` | recibo 200 y el cuerpo es exactamente `[<Temporal de Ana>]` |
| CA-226 | `GET /contratos` · RN-31 · HU-14-C2 | — | envío `fin_desde=2026-06-30&fin_hasta=2026-07-31` o `fin_desde=2026-06-01&fin_hasta=2026-06-30` (un caso por consulta) | recibo 200 y el cuerpo es exactamente `[<Temporal de Ana>]` |
| CA-227 | `GET /contratos` · RN-31 · HU-14-C3 | — | envío `fin_desde=2026-06-30&fin_hasta=2026-06-30` | recibo 200 y el cuerpo es exactamente `[<Temporal de Ana>]` |
| CA-228 | `GET /contratos` · RN-31 · HU-14-C4 | la API ha arrancado con el temporal de Marta | envío `fin_desde=2025-12-01&fin_hasta=2025-12-31` | recibo 200 y el cuerpo es exactamente `[<Temporal de Marta>]` |
| CA-229 | `GET /contratos` · RN-31 · HU-14-C5 | la API ha arrancado con el indefinido de Luis | envío `fin_desde=0001-01-01&fin_hasta=9999-12-31` | recibo 200 y el cuerpo es `[]` |
| CA-230 | `GET /contratos` · RN-31 · HU-14-C6 | — | envío `fin_desde=2027-01-01&fin_hasta=2027-12-31` | recibo 200 y el cuerpo es `[]` |
| CA-231 | `GET /contratos` · RN-31 · P-43 · HU-14-C7 | — | envío `fin_desde=2026-07-31&fin_hasta=2026-06-01` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "fin_hasta"]` |
| CA-232 | `GET /contratos` · RN-31 · P-23, P-34 · HU-14-C8 | — | envío `fin_desde=2026-06-01&fin_hasta=2026-07-31`, cambiando una de las dos por `2026-02-30`, vacío, `1782777600`, `2026-06-30T00:00:00` o `30-06-2026` (un caso por fecha y valor) | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "<fecha cambiada>"]` |
| CA-233 | `GET /contratos` · RN-31 · HU-14-C9 | la API ha arrancado con las prácticas de Ana, el temporal de Luis y el temporal de Ana, en ese orden | envío `fin_desde=2026-01-01&fin_hasta=2026-12-31` | recibo 200 y el cuerpo es exactamente la lista de esos tres contratos en el orden 1, 2, 3 de `id_contrato` |
| CA-234 | `GET /contratos` · RN-31 · P-26 · HU-14-C10 | — | envío `fin_desde=2026-06-01&fin_hasta=2026-07-31` y además `tipo=temporal` o `vencidos=true` (un caso por parámetro) | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "<parámetro>"]` |
| CA-235 | `GET /contratos` · RN-31 · P-24 · HU-14-C10 | — | envío `fin_desde=2026-12-01&fin_desde=2026-06-01&fin_hasta=2026-12-31&fin_hasta=2026-07-31` | recibo 200 y el cuerpo es exactamente `[<Temporal de Ana>]` |
| CA-236 | `GET /contratos` · RN-31 · HU-14-C11 | la API ha arrancado con el temporal de Ana, anulado, y el temporal de Luis | envío `fin_desde=2026-06-01&fin_hasta=2026-07-31`, sin más o con `anulados=false` (un caso por consulta) | recibo 200 y el cuerpo es `[]` |
| CA-237 | `GET /contratos` · RN-31 · HU-14-C12 | — | envío solo `fin_hasta=2026-07-31` o solo `fin_desde=2026-06-01` (un caso por fecha que falta) | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "<fecha que falta>"]` |
| CA-238 | `GET /contratos` · RN-31 · HU-14-C12, HU-14-C14 | — | no envío ningún parámetro | recibo 422 y `detail` tiene exactamente dos elementos, con `loc` `["query", "fin_desde"]` y `["query", "fin_hasta"]`, en cualquier orden |
| CA-239 | `GET /contratos` · RN-31 · HU-14-C13 | la API ha arrancado con el temporal de Ana, anulado, y el temporal de Luis con `fecha_fin="2026-07-15"` | envío `fin_desde=2026-06-01&fin_hasta=2026-07-31&anulados=true` | recibo 200 y el cuerpo es exactamente `[<Temporal de Ana, anulado>]` |
| CA-240 | `GET /contratos` · RN-31 · P-39 · HU-14-C13 | los mismos contratos que en CA-239 | envío `fin_desde=2026-06-01&fin_hasta=2026-07-31` con `anulados=1` o con `anulados=0` (un caso por valor) | recibo 200 y el cuerpo es exactamente la lista con el de Ana, anulado, con `1`, y con el de Luis, con `0` |
| CA-241 | `GET /contratos` · RN-31 · P-39 · HU-14-C13 | — | envío `fin_desde=2026-06-01&fin_hasta=2026-07-31` con `anulados=quizás` o con `anulados=` (un caso por valor) | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "anulados"]` |
| CA-242 | `GET /contratos` · RN-31 · P-39 · HU-14-C13 | los mismos contratos que en CA-239 | envío `fin_desde=2026-06-01&fin_hasta=2026-07-31&anulados=true&anulados=false` | recibo 200 y el cuerpo es exactamente la lista con el de Luis |
| CA-243 | `GET /contratos` · RN-31 · P-43 · HU-14-C14 | — | envío solo `fin_hasta=2026-02-30` | recibo 422 y `detail` tiene exactamente dos elementos, con `loc` `["query", "fin_desde"]` y `["query", "fin_hasta"]`, en cualquier orden |

### Contratos solapados

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), y con los contratos que se
indican, en ese orden.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-262 | `GET /contratos/solapados` · RN-34 · P-45 · HU-16-C1, HU-16-C11 | el temporal de Ana, el indefinido de Luis y las prácticas de Ana | pido `GET /contratos/solapados` | recibo 200 y el cuerpo es exactamente `[<Solape de Ana>]` |
| CA-263 | `GET /contratos/solapados` · RN-34 · P-45 · HU-16-C2 | el temporal de Ana y las prácticas de Ana con `fecha_inicio="2026-06-30"` | pido `GET /contratos/solapados` | recibo 200 y el cuerpo es exactamente `[<Solape de Ana>]`, con `primer_dia` y `ultimo_dia` `"2026-06-30"` |
| CA-264 | `GET /contratos/solapados` · RN-34 · HU-16-C2 | el temporal de Ana y las prácticas de Ana con `fecha_inicio="2026-07-01"` | pido `GET /contratos/solapados` | recibo 200 y el cuerpo es `[]` |
| CA-265 | `GET /contratos/solapados` · RN-34 · P-45 · HU-16-C3 | el temporal de Ana con `id_empleado=2` y el indefinido de Luis | pido `GET /contratos/solapados` | recibo 200 y el cuerpo es exactamente `[{"id_empleado": 2, "id_contrato_menor": 1, "id_contrato_mayor": 2, "primer_dia": "2026-01-01", "ultimo_dia": "2026-06-30"}]` |
| CA-266 | `GET /contratos/solapados` · RN-34 · HU-16-C3 | el indefinido de Luis y el temporal de Marta con `id_empleado=2` y `fecha_fin="2025-08-31"` | pido `GET /contratos/solapados` | recibo 200 y el cuerpo es `[]` |
| CA-267 | `GET /contratos/solapados` · RN-34 · HU-16-C4 | el temporal de Ana y las prácticas de Ana con `id_empleado=2` | pido `GET /contratos/solapados` | recibo 200 y el cuerpo es `[]` |
| CA-268 | `GET /contratos/solapados` · RN-34 · P-45 · HU-16-C5 | el temporal de Ana y las prácticas de Ana | pido `GET /contratos/solapados`, anulo las prácticas de Ana y lo pido otra vez | recibo 200 las dos veces, primero con exactamente `[<Solape de Ana>]` y después con `[]` |
| CA-269 | `GET /contratos/solapados` · RN-34 · P-45 · HU-16-C6 | las prácticas de Ana con `id_empleado=3` y `fecha_inicio="2025-06-01"`, y el temporal de Marta | pido `GET /contratos/solapados` | recibo 200 y el cuerpo es exactamente `[{"id_empleado": 3, "id_contrato_menor": 3, "id_contrato_mayor": 4, "primer_dia": "2025-06-01", "ultimo_dia": "2025-12-31"}]` |
| CA-270 | `GET /contratos/solapados` · RN-34 · P-40 · HU-16-C7 | ningún contrato | pido `GET /contratos/solapados` | recibo 200 y el cuerpo es `[]`, no el 422 de un `id_contrato` no válido |
| CA-271 | `POST /empleados/{id}/contratos` y `PUT /contratos/{id_contrato}` · RN-34 · HU-16-C8 | el temporal de Ana | registro las prácticas de Ana y después corrijo el contrato recibido, el 2, con sus mismos datos y `salario_anual=19000` | recibo 201 y después 200, y los cuerpos son exactamente las prácticas de Ana con `id_contrato=2`, el segundo con `salario_anual=19000`, sin ningún otro campo |
| CA-272 | `GET /contratos/solapados` · RN-34 · P-26 · HU-16-C9 | el temporal de Ana y las prácticas de Ana | pido `GET /contratos/solapados` con `tipo=temporal`, `vencidos=true` o `anulados=true` (un caso por parámetro) | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "<parámetro>"]` |
| CA-273 | `GET /contratos/solapados` · RN-34 · P-45 · HU-16-C10, HU-16-C14 | el temporal de Ana con `id_empleado=2`, el indefinido de Luis, las prácticas de Ana y el temporal de Marta con `id_empleado=1` y `fecha_fin="2026-03-31"` | pido `GET /contratos/solapados` | recibo 200 y el cuerpo es exactamente `[{"id_empleado": 1, "id_contrato_menor": 3, "id_contrato_mayor": 4, "primer_dia": "2026-03-01", "ultimo_dia": "2026-03-31"}, {"id_empleado": 2, "id_contrato_menor": 1, "id_contrato_mayor": 2, "primer_dia": "2026-01-01", "ultimo_dia": "2026-06-30"}]` |
| CA-274 | `GET /contratos/solapados` · RN-34 · P-45 · HU-16-C12 | el temporal de Ana con `id_empleado=2`, `tipo="indefinido"` y `fecha_fin` `null`, y el indefinido de Luis | pido `GET /contratos/solapados` | recibo 200 y el cuerpo es exactamente `[{"id_empleado": 2, "id_contrato_menor": 1, "id_contrato_mayor": 2, "primer_dia": "2026-01-01", "ultimo_dia": null}]` |
| CA-275 | `GET /contratos/solapados` · RN-34 · P-45 · HU-16-C13, HU-16-C14 | las prácticas de Ana, el indefinido de Luis con `id_empleado=1` y el temporal de Ana | pido `GET /contratos/solapados` | recibo 200 y el cuerpo tiene exactamente tres elementos, todos con `id_empleado=1`, en este orden: contratos 1 y 2, del 2026-01-01 al 2026-06-30; 1 y 3, del 2026-03-01 al 2026-06-30, y 2 y 3, del 2026-03-01 al 2026-12-31 |
| CA-276 | `GET /contratos/solapados` · RN-34 · P-45 · HU-16-C15 | el temporal de Ana del `"2024-01-01"` al `"2024-06-30"` y las prácticas de Ana del `"2024-03-01"` al `"2024-12-31"` | pido `GET /contratos/solapados` | recibo 200 y el cuerpo es exactamente `[<Solape de Ana>]`, con `primer_dia="2024-03-01"` y `ultimo_dia="2024-06-30"` |
| CA-277 | `GET /contratos/solapados` · RN-34 · P-45 · HU-16-C16 | el temporal de Ana y las prácticas de Ana | corrijo las prácticas de Ana con `fecha_inicio="2026-07-01"`, pido `GET /contratos/solapados`, las corrijo con `fecha_inicio="2026-03-01"` y lo pido otra vez | las dos consultas dan 200, primero con `[]` y después con exactamente `[<Solape de Ana>]` |

### Arranque

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-24 | RN-36 · HU-03-C1 | el fichero de datos contiene a Ana, Luis y Marta | arranco la API y pido los `id` 1, 2 y 3 | recibo 200 en los tres y cada cuerpo es exactamente el empleado guardado |
| CA-26 | RN-01, RN-36 · HU-03-C2 | el fichero de datos contiene a Ana, a Luis y a Marta con `id=5` en lugar de 3 | arranco la API y doy de alta a Eva | recibo 201 con `id=6` |
| CA-27 | RN-08, RN-36 · HU-03-C2 | el fichero de datos contiene a Ana, Luis y Marta | arranco la API y doy de alta a Eva | el fichero sigue conteniendo a Ana, Luis y Marta sin cambios, además de a Eva |
| CA-28 | RN-42 · P-56 · HU-03-C3, HU-18-C7 | la base de datos no tiene ninguna de las dos tablas | arranco la API y pido `GET /empleados/1` | la API arranca y recibo 404 con `{"detail": "Empleado no encontrado"}` |
| CA-29 | RN-42 · P-56 · HU-03-C3, HU-18-C7 | la base de datos no tenía ninguna de las dos tablas y la API ha arrancado | doy de alta a Ana | recibo 201 con `id=1` y la base de datos contiene a Ana |
| CA-30 | RN-41, RN-43 · P-57, P-59 · HU-03-C4, HU-17-C7, HU-17-C19, HU-18-C13, HU-18-C15 | la base de datos contiene a Ana con `cargo="director"` | arranco la API | el arranque falla con un `ValueError` con el mensaje `Base de datos dañada: <nombre>`, y la API no atiende peticiones |
| CA-33 | RN-41, RN-43 · P-57 · HU-03-C4, HU-17-C9, HU-18-C13 | la base de datos tiene las dos tablas, pero a Ana le falta el `email`, o la tabla `empleados`, con Ana, no tiene la columna `email` (un caso por forma) | arranco la API | el arranque falla con el error de CA-30 y el contenido del fichero es idéntico al de antes |
| CA-34 | RN-41, RN-43 · P-57 · HU-03-C4, HU-17-C9 | el fichero de datos contiene a Ana y a Luis, los dos con `id=1` | arranco la API | el arranque falla con el error de CA-30 y el contenido del fichero es idéntico al de antes |
| CA-37 | RN-36, RN-41 · P-08 · HU-03-C1 | el fichero de datos contiene a Ana con `email="Ana@EMPRESA.com"` | arranco la API y pido `GET /empleados/1` | recibo 200 con `email="Ana@EMPRESA.com"` |
| CA-38 | RN-36, RN-41 · P-08 · HU-03-C1 | el fichero de datos contiene a Ana con `nombre=" Ana López "` | arranco la API y pido `GET /empleados/1` | recibo 200 con `nombre=" Ana López "` |
| CA-41 | RN-41, RN-43 · P-08, P-57 · HU-03-C4, HU-17-C9 | el fichero de datos contiene a Ana con `nombre="   "` | arranco la API | el arranque falla con el error de CA-30 y el contenido del fichero es idéntico al de antes |
| CA-48 | RN-44 · HU-03-C2, HU-17-C4 | la API ha arrancado con Ana, Luis y Marta guardados | envío el alta de Eva y el guardado falla | el contenido del fichero de datos es idéntico al de antes |
| CA-137 | RN-41, RN-43 · P-38, P-57 · HU-08-C4, HU-08-C30, HU-17-C9 | el fichero de datos contiene a Ana, y el temporal de Ana con `id_empleado=4` | arranco la API | el arranque falla con el error de CA-30 y el contenido del fichero es idéntico al de antes |
| CA-138 | RN-41, RN-43 · P-38, P-57 · HU-08-C9, HU-08-C30, HU-17-C9 | el fichero de datos contiene a Ana y a Luis, y el temporal de Ana y el indefinido de Luis, los dos con `id_contrato=1` | arranco la API | el arranque falla con el error de CA-30 y el contenido del fichero es idéntico al de antes |
| CA-139 | RN-22, RN-41, RN-43 · P-38, P-57 · HU-08-C6, HU-08-C10, HU-08-C12, HU-08-C14, HU-08-C30, HU-17-C9, HU-18-C13 | la base de datos contiene a Ana y el temporal de Ana sin `tipo`, con `fecha_inicio` `'infinity'`, con `fecha_fin` `null`, con `fecha_fin="2025-12-31"` o con `salario_anual` `0`, `'Infinity'` o `'NaN'`, que son valores de PostgreSQL (un caso por cambio) | arranco la API | el arranque falla con el error de CA-30 y el contenido del fichero es idéntico al de antes |
| CA-220 | RN-41, RN-43 · P-57 · HU-13-C11, HU-13-C25, HU-18-C13 | la base de datos contiene a Ana y el temporal de Ana con la columna `anulado` a `NULL` | arranco la API | el arranque falla con el error de CA-30 y el contenido del fichero es idéntico al de antes |
| CA-222 | RN-36, RN-41 · HU-13-C23 | el fichero de datos contiene a Ana y el temporal de Ana con `anulado=false` | arranco la API y pido `GET /empleados/1/contratos` | la API arranca, recibo 200 y el cuerpo es exactamente `[<Temporal de Ana>]`, sin `anulado` |
| CA-223 | RN-08, RN-27, RN-41 · HU-13-C14, HU-13-C23 | la API ha arrancado con el fichero de CA-222 | registro el indefinido de Luis con `id_empleado=1`, es decir, para Ana | recibo 201 y la lista `contratos` del fichero contiene exactamente el temporal de Ana y ese contrato, con `id_contrato=2`, los dos sin `anulado` |
| CA-224 | RN-22, RN-41, RN-43 · P-38, P-57 · HU-08-C30, HU-13-C1 | el fichero de datos contiene a Ana y el temporal de Ana, anulado, con `salario_anual=0` o con `id_empleado=4` (un caso por cambio) | arranco la API | el arranque falla con el error de CA-30 y el contenido del fichero es idéntico al de antes |
| CA-281 | RN-42 · P-56 · HU-18-C7 | la base de datos no tiene ninguna de las dos tablas | arranco la API y no envío ninguna petición | la API arranca y el fichero de datos contiene exactamente `{"empleados": [], "contratos": []}` |
| CA-282 | RN-41, RN-42, RN-43 · P-57, P-59 · HU-17-C10, HU-18-C7, HU-18-C15 | el fichero de datos contiene a Ana, pero no tiene la tabla `contratos`, o solo tiene la tabla `contratos`, vacía (un caso por tabla que falta) | arranco la API | el arranque falla con el error de CA-30 y el contenido del fichero es idéntico al de antes |
| CA-283 | RN-41 · P-57 · HU-17-C11 | el fichero de datos contiene a Ana y a Luis, los dos con `email="ana@empresa.com"` | arranco la API y pido `GET /empleados` | la API arranca, recibo 200 y el cuerpo es exactamente `[<Ana>, <Luis>]`, con Luis con ese `email` |
| CA-284 | RN-42, RN-43 · P-59 · HU-17-C15, HU-17-C19, HU-18-C7, HU-18-C15 | la base de datos no tiene ninguna de las dos tablas, y es de solo lectura o ya tiene un tipo enumerado llamado `contratos`, que impide crear la tabla con ese nombre (un caso por causa) | arranco la API | el arranque falla con un `OSError` con el mensaje `No se pueden crear las tablas en la base de datos: <nombre>`, y la base de datos sigue sin tener ninguna de las dos tablas |
| CA-286 | RN-43 · P-59, P-60 · HU-17-C16, HU-17-C19, HU-17-C20, HU-18-C14, HU-18-C15 | la base de datos contiene a Ana y está bloqueada | arranco la API | el arranque falla con un `OSError` con el mensaje `No se puede leer la base de datos: <nombre>`, y su contenido es idéntico al de antes |
| CA-314 | RN-43, RN-45 · P-60 · HU-17-C20, HU-18-C14 | el fichero de datos contiene a Ana y está bloqueado | arranco la API, el bloqueo termina durante la espera y pido `GET /empleados/1` | la API arranca y recibo 200 con exactamente el cuerpo de Ana |
| CA-323 | RN-42 · HU-18-C3, HU-18-C7 | la base de datos contiene a Ana, Luis y Marta y los cuatro contratos de ejemplo | arranco la API, no envío ninguna petición y la paro | el contenido de la base de datos es idéntico al de antes |
| CA-324 | RN-41 · P-57 · HU-18-C1 | la base de datos no tiene ninguna de las dos tablas | se llama a `storage.crear_tablas()` | las dos tablas tienen exactamente las columnas de la sección 4, con su tipo de PostgreSQL, y solo `fecha_fin` admite `NULL` |
| CA-325 | `storage.crear_tablas()` · RN-42 · P-56 · HU-18-C7 | la base de datos solo tiene la tabla `empleados`, con Ana | se llama a `storage.crear_tablas()`, sin arrancar la API | la base de datos contiene exactamente `{"empleados": [<Ana>], "contratos": []}` |
| CA-334 | RN-41, RN-42 · P-57 · HU-18-C13 | la base de datos tiene las dos tablas, sin filas y con todas sus columnas, pero `activo` está declarada `INTEGER` en lugar de `BOOLEAN` | arranco la API y pido `GET /empleados` | la API arranca, recibo 200 y el cuerpo es exactamente `[]` |

### Configuración de la conexión

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-316 | RN-46 · P-61 · HU-18-C4 | en otro proceso, `DATABASE_URL` está en `.env` y no en el sistema | se importa `app.storage` | `storage.URL_DB` es la dirección de `.env` |
| CA-317 | RN-46 · P-61 · HU-18-C4 | en otro proceso, `DATABASE_URL` tiene una dirección en el sistema y otra distinta en `.env` | se importa `app.storage` | `storage.URL_DB` es la dirección del sistema |
| CA-318 | RN-43, RN-46 · P-59, P-61 · HU-18-C4, HU-18-C5, HU-18-C15 | en otro proceso, `DATABASE_URL` está vacía o tiene solo tres espacios en el sistema, y tiene una dirección en `.env` (un caso por valor) | arranco la API | el arranque falla con un `ValueError` con el mensaje `Falta la variable DATABASE_URL o está vacía` |
| CA-319 | RN-43, RN-46 · P-59, P-61 · HU-18-C4, HU-18-C5, HU-18-C15 | en otro proceso, `DATABASE_URL` no está en el sistema ni en ningún `.env`, o solo está en un `.env` de la carpeta que contiene a la de trabajo (un caso por forma) | arranco la API | el arranque falla con el error de CA-318 |
| CA-320 | RN-43 · P-59, P-60 · HU-18-C8, HU-18-C15 | PostgreSQL está parado, la contraseña de `storage.URL_DB` es incorrecta o su base de datos no existe (un caso por causa) | arranco la API | en menos de 8 segundos, el arranque falla con un `OSError` con el mensaje `No se puede conectar con la base de datos: revisa DATABASE_URL y que PostgreSQL esté en marcha` |
| CA-321 | RN-43 · P-59, P-60, P-61 · HU-18-C4, HU-18-C8, HU-18-C15 | `storage.URL_DB` apunta a un puerto de `127.0.0.1` que acepta la conexión, pero no contesta nunca, sin opciones o con la opción `connect_timeout=60`, o a dos servidores así, `127.0.0.1:<p1>,127.0.0.1:<p2>`, sin opciones (un caso por dirección) | arranco la API | en menos de 8 segundos, el arranque falla con el error de CA-320 |
| CA-322 | RN-46 · P-59 · HU-18-C6, HU-18-C8, HU-18-C15 | `storage.URL_DB` tiene la contraseña inventada `clave-inventada` y PostgreSQL la rechaza, o está mal escrita: `postgresql://usuario:clave-inventada%zz@127.0.0.1:5432/directorio` (un caso por dirección) | arranco la API | el arranque falla con el error de CA-320, y ni el mensaje ni la traza completa del error, como la escribe `traceback`, contienen `clave-inventada` |

### Base de datos de los tests

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-332 | RN-48 · P-62 · HU-18-C12 | `TEST_DATABASE_URL` no está ni en el sistema ni en `.env`; está vacía; es `postgresql://usuario:clave-inventada@127.0.0.1:5432/empleados`, o es `postgresql://usuario:clave-inventada@127.0.0.1/directorio_test`, sin puerto, y `DATABASE_URL` es `postgresql://otro:otra-clave@localhost:5432/directorio_test` o la misma con `[::1]` en lugar de `localhost` (un caso por forma) | se ejecuta `pytest` en un proceso aparte: en el primer caso, desde una carpeta temporal sin `.env`, como en CA-335; en los demás, desde la carpeta del proyecto y con esas variables en el sistema | termina con un código distinto de 0 sin ejecutar ningún test, y su salida contiene `TEST_DATABASE_URL` y no contiene `clave-inventada` ni `otra-clave` |
| CA-333 | RN-48 · HU-18-C12 | la suite está en marcha | se consulta `storage.URL_DB` | es la dirección de `TEST_DATABASE_URL`, y el nombre de la base de datos con la que conecta acaba en `_test` |
| CA-335 | RN-48 · P-62 · HU-18-C12 | `TEST_DATABASE_URL` está en el sistema, con la dirección de la base de datos de los tests, y `DATABASE_URL` no está ni en el sistema ni en `.env` | se ejecuta `pytest`, solo con el test de CA-333, en un proceso aparte y desde una carpeta temporal sin `.env` | termina con el código 0 y un test pasado |

### Fichero de datos con la API en marcha

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), y con los cuatro contratos
de ejemplo, salvo que se indique otra cosa.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-290 | RN-08, RN-36, RN-44 · HU-18-C1 | la API ha arrancado con una base de datos sin ninguna de las dos tablas, desde una carpeta de trabajo vacía | doy de alta a Ana y registro el temporal de Ana | sin parar la API, la base de datos contiene exactamente `{"empleados": [<Ana>], "contratos": [<Temporal de Ana>]}` y la carpeta de trabajo sigue vacía |
| CA-291 | RN-44 · P-11 · HU-17-C4, HU-18-C9 | he enviado el alta de Eva y el guardado ha fallado, con un 500 | paro la API, la vuelvo a arrancar y pido `GET /empleados` | recibo 200 y el cuerpo es exactamente `[<Ana>, <Luis>, <Marta>]` |
| CA-292 | RN-45 · P-11, P-63 · HU-17-C12, HU-17-C13, HU-18-C9 | PostgreSQL está parado | envío cada una de las doce peticiones (un caso por petición) | recibo 500, con el cuerpo que da FastAPI por defecto, y, cuando PostgreSQL vuelve, el contenido de la base de datos es idéntico al de antes |
| CA-294 | RN-45 · P-11, P-53, P-54 · HU-17-C12, HU-17-C13, HU-17-C17 | otro programa ha borrado la tabla `contratos` o ha cambiado a 0 el `salario_anual` del temporal de Ana | pido `GET /contratos/1`, `GET /empleados/1/contratos`, `GET /contratos?fin_desde=2026-01-01&fin_hasta=2026-12-31` o `GET /contratos/solapados`, corrijo el temporal de Ana con `salario_anual=26000` o lo anulo (un caso por daño y petición) | recibo 500 y el contenido del fichero es idéntico al de después del daño |
| CA-295 | RN-45 · P-11, P-60 · HU-17-C12, HU-17-C13, HU-17-C20, HU-18-C11 | el fichero de datos está bloqueado | envío cada una de las tres peticiones (un caso por petición) | recibo 500 y el contenido del fichero es idéntico al de antes |
| CA-297 | RN-45 · P-11, P-60 · HU-17-C14 | el fichero de datos está bloqueado y `GET /empleados` ha dado 500 | se desbloquea y, sin parar la API, pido `GET /empleados` y doy de alta a Eva | recibo 200 con exactamente `[<Ana>, <Luis>, <Marta>]` y después 201 con `id=4` |
| CA-299 | RN-44, RN-45 · P-11, P-51, P-60 · HU-17-C2, HU-17-C4, HU-17-C18, HU-17-C20, HU-18-C14 | el fichero de datos está bloqueado solo para escribir, desde antes de arrancar | arranco la API, pido `GET /empleados` y envío el alta de Eva | la API arranca, recibo 200 con exactamente `[<Ana>, <Luis>, <Marta>]` y después 500, y el contenido del fichero es idéntico al de antes |
| CA-300 | RN-44, RN-45 · P-11, P-51, P-61 · HU-17-C2, HU-17-C4, HU-17-C18, HU-18-C2, HU-18-C4 | la base de datos es de solo lectura, desde antes de arrancar | arranco la API, pido `GET /empleados` y envío el alta de Eva | la API arranca, recibo 200 con exactamente `[<Ana>, <Luis>, <Marta>]` y después 500, y el contenido del fichero es idéntico al de antes |
| CA-301 | `GET /empleados` · RN-32, RN-45 · P-63 · HU-17-C2, HU-17-C12, HU-18-C2 | PostgreSQL está parado | pido `GET /empleados?cargo=director` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "cargo"]` |
| CA-302 | `/empleados/{id}` y `/empleados/{id}/contratos` · RN-15 · P-01 · HU-17-C2 | — | envío `GET`, `PUT` (con los datos de Eva y `activo=true`) y `DELETE /empleados/99999999999999999999`, y `GET` y `POST /empleados/99999999999999999999/contratos` (con los datos del temporal de Ana), un caso por petición | recibo 404 con `{"detail": "Empleado no encontrado"}` |
| CA-303 | `/contratos/{id_contrato}` · RN-15 · P-41 · HU-17-C2 | — | envío `GET`, `PUT` (con los datos del temporal de Ana) y `DELETE /contratos/99999999999999999999`, un caso por petición | recibo 404 con `{"detail": "Contrato no encontrado"}` |
| CA-304 | `POST /empleados` · RN-02, RN-06 · P-01, P-20 · HU-17-C2 | la API ha arrancado con Ana guardada con `email="ÑANA@empresa.com"` | envío el alta de Eva con `email="ñana@empresa.com"` | recibo 409 con `{"detail": "Ya existe un empleado con ese email"}` y no se guarda nada |
| CA-305 | RN-01, RN-15, RN-21, RN-44 · P-11, P-58 · HU-17-C4 | la API ha arrancado con Ana guardada con `id=9223372036854775807`, o con Ana y el temporal de Ana con `id_contrato=9223372036854775807` (un caso por tabla) | doy de alta a Eva en el primer caso o registro las prácticas de Ana en el segundo | recibo 500 y el contenido del fichero es idéntico al de antes |
| CA-306 | `GET /empleados` · RN-45 · P-53, P-54 · HU-17-C17 | otro programa ha borrado la tabla `contratos` o ha cambiado a 0 el `salario_anual` del temporal de Ana (un caso por daño) | pido `GET /empleados` | recibo 200 y el cuerpo es exactamente `[<Ana>, <Luis>, <Marta>]` |
| CA-307 | `POST /empleados` · RN-45 · P-53, P-54 · HU-17-C17 | otro programa ha cambiado a 0 el `salario_anual` del temporal de Ana | doy de alta a Eva | recibo 201 con `id=4`, la tabla `empleados` contiene exactamente a Ana, Luis, Marta y Eva, y el temporal de Ana sigue con `salario_anual` a 0 |
| CA-308 | RN-43, RN-45 · P-53, P-57 · HU-17-C7, HU-17-C17 | otro programa ha cambiado a 0 el `salario_anual` del temporal de Ana y después he dado de alta a Eva | paro la API y la vuelvo a arrancar | el arranque falla con el error de CA-30 y el contenido del fichero es idéntico al de antes de volver a arrancar |
| CA-309 | RN-45 · P-11, P-54 · HU-17-C12, HU-17-C13 | otro programa ha cambiado a `NULL` el `email` de Luis | pido `GET /empleados`, `GET /empleados?cargo=desarrollador` o `GET /empleados/2`, doy de alta a Eva o actualizo a Ana con `cargo="manager"` (un caso por petición) | recibo 500 y el contenido del fichero es idéntico al de después del daño |
| CA-310 | RN-45 · P-53, P-54 · HU-17-C17 | otro programa ha cambiado a `"director"` el `cargo` de Luis | pido `GET /empleados/1`, doy de alta a Eva o actualizo a Ana con `cargo="manager"` (un caso por petición) | recibo, respectivamente, 200 con exactamente el cuerpo de Ana, 201 con `id=4` o 200 con exactamente el cuerpo de Ana con `cargo="manager"` |
| CA-311 | RN-45 · P-01, P-41, P-51 · HU-17-C18 | el fichero de datos está bloqueado solo para escribir | envío `PUT /empleados/4` con los datos de Eva y `activo=true`, `DELETE /empleados/4`, `POST /empleados/4/contratos` o `PUT /contratos/5` con los datos del temporal de Ana, o `DELETE /contratos/5` (un caso por petición) | recibo 404, con `{"detail": "Empleado no encontrado"}` en las tres primeras y `{"detail": "Contrato no encontrado"}` en las otras dos |
| CA-312 | RN-45 · P-01, P-31, P-41, P-51 · HU-17-C18 | he anulado el temporal de Ana y después el fichero de datos está bloqueado solo para escribir | envío el alta de Eva con `email="ana@empresa.com"`, actualizo a Ana con `email="luis@empresa.com"`, registro el temporal de Marta o corrijo el temporal de Ana (un caso por petición) | recibo 409, con `{"detail": "Ya existe un empleado con ese email"}` en las dos primeras, `{"detail": "El empleado está de baja"}` en la tercera y `{"detail": "El contrato está anulado"}` en la última |
| CA-313 | RN-45 · P-60 · HU-17-C20 | el fichero de datos está bloqueado y envío `GET /empleados` o el alta de Eva, o está bloqueado solo para escribir y envío el alta de Eva (un caso por bloqueo y petición) | el bloqueo termina durante la espera | recibo 200 con exactamente `[<Ana>, <Luis>, <Marta>]` en la consulta y 201 con `id=4` en las altas |
| CA-326 | RN-45 · P-11, P-60, P-61 · HU-18-C4, HU-18-C11 | la base de datos está bloqueada, y `storage.URL_DB` es la dirección de los tests, tal cual o con la opción `options=-c lock_timeout=60000`, codificada como pide una dirección (un caso por dirección) | pido `GET /empleados` | recibo 500, y la respuesta tarda entre 4 y 8 segundos |
| CA-327 | RN-45 · P-11, P-63 · HU-18-C9 | PostgreSQL está parado y `GET /empleados` ha dado 500 | PostgreSQL vuelve y, sin parar la API, pido `GET /empleados` y doy de alta a Eva | recibo 200 con exactamente `[<Ana>, <Luis>, <Marta>]` y después 201 con `id=4` |
| CA-328 | RN-44 · P-11 · HU-17-C6, HU-18-C2, HU-18-C9 | — | envío el alta de Eva y la conexión se corta durante el guardado; después la repito sin que se corte | la primera vez recibo 500 y el contenido de la base de datos es idéntico al de antes; la segunda, 201 con `id=4` |

## 8. Requisitos no funcionales

- Plataforma: Python 3.13 o 3.14 con FastAPI.
- Persistencia: base de datos PostgreSQL, con el formato de RN-41 y la codificación `UTF8`. Se usan `psycopg` (versión 3), sin
  ORM, y `python-dotenv` para leer `.env`.
- Conexiones: una por operación, que se cierra al terminar, sin pool. Esperan como mucho unos 5 segundos para conectar y otros 5
  ante un bloqueo (P-60).
- Procesos: un solo proceso de la API. Con varios, dos altas a la vez podrían calcular el mismo id.
- Tablas anteriores: N/A. Es la primera versión con PostgreSQL y no hay datos que migrar.
- Entorno: el servidor y las bases de datos, también la de los tests, los prepara el humano. Sin un PostgreSQL en marcha no se
  pueden ejecutar ni la API ni los tests.
- Autenticación: N/A.

- Interfaz para pruebas (módulo `app/storage.py`):
  - `storage.URL_DB`: dirección (`str`) de la base de datos. Al importar el módulo toma el valor de `DATABASE_URL` (RN-46), o
    `""` si falta. Importar el módulo no conecta con PostgreSQL ni falla si la variable falta: el error se da al arrancar.
  - `storage.crear_tablas()`: sin argumentos, crea en la base de datos de `storage.URL_DB` las tablas de la sección 4 que
    falten, y nunca borra datos. Las tablas admiten todo lo que cumple RN-41, también emails repetidos. Al arrancar, la API
    solo la usa si no existe ninguna de las dos (RN-42).
  - `storage.hoy()`: sin argumentos, devuelve como `datetime.date` la fecha local del equipo en ese momento
    (P-37).
  - `storage.URL_DB` se consulta en cada acceso a los datos, así que un test PUEDE cambiarla por otra dirección. Los tests
    ponen la de `TEST_DATABASE_URL` (RN-48), y preparan y leen los datos con su propia conexión de `psycopg`.
  - `storage.RUTA_DB` deja de existir (sprint 7).
  - `storage.hoy` se consulta en cada listado con el filtro `vencidos`, nunca al arrancar ni al importar, y es
    la única fuente de la fecha de hoy. Así, un test PUEDE sustituirla en el módulo `storage` por otra función
    que devuelva una fecha fija, y el cambio vale desde la siguiente consulta. Lo restaura
    el test.
  - `storage.reset()` y `storage.cargar()` dejan de existir (sprint 6): no hay datos en memoria que vaciar ni que cargar.
  - La base de datos se prepara o se comprueba al arrancar la aplicación, no al importar sus módulos. En un test, arrancar
    es entrar en `with TestClient(app)`, y parar y volver a arrancar es salir y entrar de nuevo.

## 9. Preguntas abiertas

Las marcadas las decidió el humano, P-01 a P-39 el 2026-12-27 y P-40 a P-45 (sprint 5) el 2026-12-28: la suposición
queda aprobada como está escrita, salvo en P-02, P-03, P-12 a P-14, P-16, P-18 a P-22, P-26 y P-38, que llevan su
decisión. P-46 a P-55 (sprint 6) las decidió el 2026-12-28: P-47 a P-52, P-54 y P-55 quedan aprobadas como están escritas, y
P-46 y P-53 llevan su decisión. P-56, P-58 y P-60 (sprint 7) recogen lo que decidió el 2026-12-28 en HU-18 y en
`docs/criterios-postgresql.md`. P-57, P-59 y P-61 a P-63 (sprint 7) las decidió el 2026-12-28 y quedan aprobadas como están
escritas. No queda ninguna pendiente.

El 2026-12-28 el humano aprobó también las sustituciones del sprint 7: RN-35 por RN-41, RN-37 por RN-42, RN-38 por RN-43,
RN-39 por RN-44, RN-40 por RN-45, P-46 por P-56, P-47 por P-57, P-49 por P-58, P-50 por P-59 y P-52 por P-60; y las reglas
nuevas RN-46, RN-47 y RN-48.

Desde el sprint 7, P-11, P-51, P-53, P-54 y P-55 siguen en vigor, porque tratan de los datos: donde dicen "el fichero", se
entiende la base de datos (sección 3). Lo que dicen de un fichero borrado o sin permiso de lectura vale para una base de datos
que no se puede leer (RN-45).

Lo que P-01, P-02, P-03, P-09 y P-14 a P-20 dicen del alta vale también para la actualización, y lo que P-05,
P-12 y P-21 dicen del `id` de la consulta, también para el de la actualización y el de la baja (sprint 3).

Lo que P-11 y P-15 a P-18 dicen del alta vale también para el registro de un contrato; lo que P-05, P-12 y P-21
dicen del `id` de la consulta, para el del empleado al registrar y al listar sus contratos, y lo que P-22, hoy P-58, dice
del `id` siguiente, para el `id_contrato` siguiente (sprint 4).

Lo que P-11, P-15 a P-18 y P-33 a P-35 dicen del registro de un contrato vale también para la corrección, y lo que dice
P-11, para la anulación; lo que P-05, P-12 y P-21 dicen del `id` de la consulta, para el `id_contrato` al consultar,
corregir y anular. P-23 a P-25 valen también para los filtros nuevos y P-34, para las dos fechas de `GET /contratos`
(sprint 5).

- [x] **P-01 (códigos y mensajes de error):** los criterios dicen "se rechaza" o "se me indica" sin
  fijar el código. Suposición: 422 con el formato estándar de FastAPI si los datos no son válidos; 409
  con `Ya existe un empleado con ese email` si el email está repetido; 404, que fija el enunciado, con
  `Empleado no encontrado`.
- [x] **P-02 (mayúsculas del email):** ¿cómo se guarda un email con mayúsculas? Decisión: se pasa entero
  a minúsculas, no solo el dominio. `Ana@EMPRESA.com` se guarda y se devuelve como `ana@empresa.com`.
- [x] **P-03 (espacios en el nombre):** ¿se quitan los espacios del principio y del final? Decisión: sí,
  y no solo el espacio, sino todos los caracteres de espaciado, que son aquellos para los que
  `str.isspace()` de Python es verdadero. Los interiores no se tocan.
- [x] **P-04 (campos desconocidos):** los criterios solo hablan de `id` y `activo`. Suposición:
  cualquier otro campo desconocido del alta también se ignora sin error. *Precisada por P-18 (sprint 1).*
  *Ampliada a la actualización por decisión del humano, HU-06-C11 (sprint 3).* *Ampliada al registro de un
  contrato por decisión del humano, HU-08-C20 (sprint 4).* *Ampliada a la corrección de un contrato, HU-12-C8
  (sprint 5).*
- [x] **P-05 (id no entero al consultar):** ¿qué se responde a `GET /empleados/abc`? Suposición: 422 con
  el formato estándar de FastAPI. Un entero que no existe, incluidos el 0 y los negativos, da 404.
  *Precisada por P-21 (sprint 1).*
- [x] **P-06 (creación del fichero):** *Sustituida por P-46 (sprint 6).* Si el fichero no existe, ¿cuándo se crea? Suposición: en la
  primera alta aceptada, no al arrancar. La carpeta que lo contiene DEBE existir.
- [x] **P-07 (fichero dañado):** *Sustituida por P-47 (sprint 6).* ¿Qué se considera dañado y cómo se avisa? Suposición: lo es si no es un
  JSON válido (también si está vacío, con 0 bytes), si no cumple RN-28 o si repite un `id`. No se
  comprueba si hay emails repetidos. El aviso es un `ValueError` con el mensaje
  `Fichero de datos dañado: <ruta>`, que detiene el arranque. *Precisada por P-18 y P-19 (sprint 1).*
  *Ampliada a los contratos por P-38 (sprint 4).*
- [x] **P-08 (datos sin normalizar en el fichero):** si el fichero ya tiene un email con mayúsculas o un
  nombre con espaciado al principio o al final, por ejemplo porque se editó a mano, ¿qué se hace al
  cargarlo? Suposición: se carga, se devuelve y se vuelve a guardar tal cual, sin corregirlo ni tratarlo
  como dañado, porque HU-03 pide recuperar los mismos datos. Ese email cuenta como repetido sin
  distinguir mayúsculas (RN-02). Un nombre vacío o formado solo por espaciado sí es un fichero dañado.
- [x] **P-09 (emails que `EmailStr` transforma):** `EmailStr` también acepta un email con espacios al
  principio o al final (`" ana@empresa.com "`) o con un nombre delante (`"Ana <ana@empresa.com>"`), y
  devuelve solo `ana@empresa.com`. ¿Qué se hace con ellos en el alta? Suposición: se aceptan y se guarda
  el email que devuelve `EmailStr`, en minúsculas; con él se comprueba si está repetido. Ningún CA
  depende de esta suposición.
- [x] **P-10 (cuerpo del 422 con texto no codificable):** *Sustituida por P-15 (sprint 1).* El 422 estándar repite en `input` el dato
  recibido, y con texto no codificable esa respuesta no se puede enviar. ¿Qué cuerpo se devuelve?
  Suposición: la misma lista `detail`, pero con solo `loc`, `msg` y `type` en todos sus elementos. Se
  aplica únicamente cuando el cuerpo estándar llevaría ese texto, también si procede de un campo ignorado
  y el alta se rechaza por otro motivo (CA-46). Dependían de ella CA-45, CA-46 y CA-52, que ahora citan P-15.
- [x] **P-11 (fallo al guardar):** ¿qué responde la API si no puede escribir el fichero de datos, por
  ejemplo con el disco lleno? Suposición: 500 con el cuerpo que da FastAPI por defecto, sin mensaje
  propio. Dependen de ella CA-49, CA-95, CA-102, CA-131, CA-190 y CA-199, que solo comprueban el código. *Precisada por P-22 (sprint 1).*
  *Ampliada por decisión del humano, HU-17-C12 (sprint 6): el mismo 500 vale para las consultas y los cambios que no pueden
  leer los datos que necesitan (hoy, RN-45). Dependen también de ella CA-291, CA-292, CA-294, CA-295, CA-297, CA-299, CA-300,
  CA-305, CA-309 y CA-326 a CA-328.*
- [x] **P-12 (formas del id al consultar):** ¿qué se hace con un `id` escrito como `01`, `+1` o `1.0`?
  Decisión: se interpreta como el entero 1 y se devuelve ese empleado; `abc`, `1.5` o `true` dan 422.
  Completa P-05. Sin CA propio.
- [x] **P-13 (campos desconocidos en el fichero):** *Sustituida por P-48 (sprint 6).* ¿Está dañado un fichero con campos desconocidos?
  Decisión: no; cumple el formato y se carga. Esos campos no se conservan: se pierden en el siguiente
  guardado. Si contienen texto no codificable, el fichero sí está dañado, como con ese texto en cualquier
  otra parte (RN-28). Sin CA propio. *Precisada por P-18 y P-19 (sprint 1).*
- [x] **P-14 (emails del fichero al buscar repetidos):** ¿qué texto del fichero se compara? Decisión: el
  guardado, tal cual, sin distinguir mayúsculas y minúsculas y sin extraer el email que devolvería
  `EmailStr`. `Ana <ana@empresa.com>` en el fichero no cuenta como repetido de `ana@empresa.com`. Sin CA
  propio.
- [x] **P-15 (cuerpo del 422 que no se puede enviar):** sustituye a P-10, que solo trataba el texto no
  codificable. Los números no finitos y los bytes que no son UTF-8 tampoco se pueden enviar en `input`.
  ¿Qué cuerpo se devuelve? Suposición: la forma reducida de P-10 (`detail` con solo `loc`, `msg` y `type`
  en todos sus elementos) siempre que el cuerpo estándar no se pueda enviar, y solo entonces, también si el
  dato procede de un campo ignorado y el alta se rechaza por otro motivo. Lo que P-10 decidía para el texto
  no codificable no cambia. Dependen de P-15 CA-45, CA-46, CA-52 a CA-56, CA-58, CA-60, CA-94, CA-124, CA-130 y CA-181.
- [x] **P-16 (cuerpo que no es UTF-8 con `Content-Type` JSON):** ¿se rechaza siempre y con el mismo código?
  Decisión: no, se deja lo que hace FastAPI. Si no puede decodificar el cuerpo
  (`{"nombre":"\xff"}`), 400 con `There was an error parsing the body`, en inglés. Si lo decodifica pero no
  es JSON (`\xff\xfe`), el 422 estándar. Si lo decodifica y es JSON, se valida como cualquier otra alta: una
  correcta en UTF-16 o UTF-32 se acepta con 201, y los bytes `\xed\xa0\x80` en el `nombre`, que se leen como
  un sustituto suelto, dan 422 por RN-12. Completa P-01. Dependen de ella CA-59 y CA-182. *Precisada por P-18 (sprint 1).*
- [x] **P-17 (JSON con demasiados niveles):** un alta no válida con cientos o miles de listas u objetos
  anidados podría dar también un 422 que no se puede enviar. ¿Entra en la regla? Suposición: sí, P-15 vale
  para cualquier motivo; si FastAPI no llega a leer el cuerpo, se deja su 400, como en P-16. Sin CA propio,
  porque el límite de niveles depende de la versión de Python: se comprueba revisando el código en el paso 7.
  Ese 400 es un caso de la regla general de P-18 (RN-15); el 422 reducido, de P-15, porque ahí el cuerpo sí
  se ha leído.
- [x] **P-18 (límites de lectura):** ¿qué se hace con lo que Python, FastAPI o Pydantic no pueden leer por
  sus propios límites, aunque esté en un dato que se ignoraría? Decisión: se rechaza con el error que dan,
  sin guardar nada: el 400 de FastAPI en el alta y fichero dañado al cargar (RN-15). Un alta con un entero de
  más de 4300 cifras en `id`, `activo`, `nombre` o un campo desconocido da 400; con 4300 cifras se lee, y da
  201 si el campo se ignora y 422 si es el `nombre`. Un fichero con ese entero o con más de 200 niveles en
  un campo desconocido está dañado. Esas cifras son ejemplos, no contrato. Precisa P-04, P-07, P-13, P-16 y
  P-17. Sin CA propio, porque los límites dependen de la versión: se comprueba en el paso 7. *Precisada por
  P-21 y P-22 (sprint 1).* *Lo que dice del fichero está sustituido por RN-35 y P-49 (sprint 6), hoy RN-41 y P-58.*
- [x] **P-19 (números no finitos en el fichero):** *Sustituida por P-48 (sprint 6).* ¿Está dañado un fichero con `NaN` o `Infinity` en un campo
  desconocido, si no son JSON estándar? Decisión: no; se carga, y ese campo se pierde en el siguiente
  guardado, como cualquier otro desconocido. Lo mismo vale para `-Infinity` y `1e999`, ya comprobados con el
  código del sprint 1. Precisa P-07 y P-13. Sin CA propio.
- [x] **P-20 (minúsculas en Unicode):** ¿qué significa "sin distinguir mayúsculas y minúsculas" en los
  emails con letras no ASCII? Decisión: comparar los textos tras aplicarles `str.lower()` de Python, sin más
  equivalencias. `οδοσ@empresa.com` y `ΟΔΟΣ@empresa.com` cuentan como distintos (RN-02). Precisa P-02, P-08
  y P-14. Sin CA propio.
- [x] **P-21 (id de la consulta que supera un límite):** ¿qué se responde a `GET /empleados/{id}` si el `id`
  es un entero que no se puede leer por un límite? Decisión: el 422 estándar de FastAPI, no el 404. Hoy da
  422 con más de 4300 cifras y 404 con 4300, si no existe; esas cifras son un ejemplo, no contrato. Precisa
  P-05 y P-18. Sin CA propio, porque el límite depende de la versión: se comprueba en el paso 7.
- [x] **P-22 (id siguiente que no se puede escribir):** *Sustituida por P-49 (sprint 6).* Si el fichero se editó a mano y su mayor `id` está en
  el límite, el siguiente no se puede escribir. ¿Qué responde un alta válida? Decisión: 500, como cualquier
  fallo al guardar (P-11), con las garantías de RN-13: el fichero queda intacto, sin temporal, y el alta no
  se registra. La API arranca y consulta a los empleados del fichero con normalidad. Hoy pasa con un `id` de
  4300 cifras, todas 9, porque el siguiente tendría 4301; es un ejemplo, no contrato. Solo con altas de la
  API no se llega a ese `id`. Es la única excepción al 500 de RN-15. Precisa P-11 y P-18. Sin CA propio, por
  el mismo motivo que P-21: se comprueba en el paso 7.
- [x] **P-23 (filtro vacío):** ¿qué se responde a `GET /empleados?cargo=` o `?activo=`? Suposición: se rechaza
  con el 422 estándar de FastAPI, como cualquier otro valor no válido (HU-05-C4 y HU-05-C6). Para no filtrar,
  no se envía el parámetro. Dependen de ella CA-74 y, solo en el caso vacío, CA-232 y CA-252.
- [x] **P-24 (filtro repetido):** ¿qué se hace con `GET /empleados?cargo=analista&cargo=soporte`? Suposición:
  se usa solo el último valor (`soporte`) y los anteriores se ignoran, aunque no sean válidos, que es lo que
  hace FastAPI. No se pueden pedir varios cargos a la vez. Dependen de ella CA-76 (sprint 3), CA-235 y CA-256
  (sprint 5).
- [x] **P-25 (valores de `activo` en la consulta):** ¿qué valores se admiten además de `true` y `false`?
  Suposición: los que Pydantic convierte en booleano, sin distinguir mayúsculas y minúsculas: `true`, `1`,
  `t`, `yes`, `y` y `on` para los activos, y `false`, `0`, `f`, `no`, `n` y `off` para los de baja. Cualquier
  otro, como `quizás` o `sí`, da 422; el rechazo de `quizás` lo fija HU-05-C6. Depende de ella CA-77, que
  comprueba `1` y `0` (sprint 3). Solo vale para la consulta: en el cuerpo de la actualización se aplica
  P-29.
- [x] **P-26 (parámetros desconocidos en la consulta):** ¿qué se hace en `GET /empleados` con un parámetro
  distinto de `cargo` y `activo`, por ejemplo `?puesto=analista`? Decisión: se rechaza la consulta entera con
  el 422 estándar de FastAPI (P-01), con `loc` `["query", "<parámetro>"]`, aunque los filtros sean correctos.
  También es desconocido un nombre mal escrito o con mayúsculas, como `carg` o `Cargo`. No afecta a los
  cuerpos: P-04 no cambia, así que los campos desconocidos del alta se siguen ignorando, y la
  consulta por id sigue igual. Dependen de ella CA-75, CA-218, CA-234, CA-258 y CA-272.
  *Ampliada al listado de contratos, donde el único parámetro conocido es `vencidos`, por decisión del humano, HU-09-C5
  y HU-10-C8 (sprint 4).* *Ampliada por decisión del humano, HU-13 y HU-15 (sprint 5): en `GET /empleados`
  también es conocido `nombre`, y en el listado de contratos de un empleado, `anulados`. Los demás se siguen
  rechazando, igual que en `GET /contratos` (HU-14-C10) y en `GET /contratos/solapados` (HU-16-C9).*
- [x] **P-27 (respuesta de la actualización y de la baja):** ¿qué devuelven si van bien? Los criterios no lo
  dicen. Suposición: 200 con el empleado completo, tal como queda guardado, como el alta y la consulta. La
  alternativa para la baja es 204 sin contenido, que obliga a consultar al empleado para ver cómo ha quedado.
  Dependen de ella CA-78, CA-89 a CA-93, CA-96 y CA-101.
- [x] **P-28 (varios errores a la vez al actualizar):** ¿cuál se responde? Suposición: el primero de este
  orden: 400, 422, 404 y 409. Es decir, primero se validan los datos, después se busca al empleado y por
  último se comprueba el email. Dependen de ella CA-86 y CA-87.
- [x] **P-29 (valores de `activo` en el cuerpo de la actualización):** ¿se admiten, además de `true` y
  `false`, las formas que Pydantic convierte por defecto, como `"true"`, `1` o `"yes"`? Suposición: no, solo
  los booleanos JSON `true` y `false`; cualquier otro valor da 422. Es lo que ya se exige al cargar el
  fichero, y tampoco se convierten los demás campos: un `nombre` `123` se rechaza. En la consulta sí se
  admiten (P-25), porque ahí todo valor llega como texto. Depende de ella CA-84.
- [x] **P-30 (emails ya repetidos en el fichero):** el fichero puede traer dos empleados con el mismo email
  (P-07). Si se actualiza uno sin cambiar su email, ¿se rechaza? HU-06-C5 lleva a rechazarlo y HU-06-C6, a
  aceptarlo. Suposición: se rechaza con 409, porque otro empleado tiene ese email; hay que enviar uno distinto.
  La baja no se ve afectada. Solo ocurre si el fichero se editó a mano. Depende de ella CA-104.
- [x] **P-31 (respuestas al registrar un contrato):** los criterios no fijan los códigos ni los mensajes.
  Suposición: 201 con el contrato completo; 404 con `Empleado no encontrado` si el empleado no existe, como en el
  resto de la API, y 409 con `El empleado está de baja` si lo está, porque los datos son válidos pero chocan con
  el estado del empleado. Dependen de ella CA-105, CA-111, CA-112 y CA-312.
- [x] **P-32 (varios errores a la vez al registrar un contrato):** ¿cuál se responde? Suposición: el primero de
  este orden, como en P-28: 400, 422, 404 y 409. Es decir, datos no válidos, empleado que no existe y empleado de
  baja. Si hay varios datos no válidos, el 422 los incluye todos, salvo las comprobaciones que RN-22 no llega a
  hacer. Dependen de ella CA-113, CA-162 y CA-163.
- [x] **P-33 (contrato sin fecha de fin):** ¿cómo se ve y cómo se envía? Suposición: `fecha_fin` aparece siempre,
  en las respuestas y en el fichero, con `null` si no tiene valor. Al registrar, enviar `null` equivale a no
  enviarla: se acepta con `indefinido` y se rechaza con los otros tipos. Dependen de ella CA-118, CA-119,
  CA-171, CA-179 y CA-183.
  *Precisada por P-38 para un fichero que no traiga la clave (sprint 4).* *En la base de datos, sin valor es `NULL` y la columna no
  puede faltar (RN-41).*
- [x] **P-34 (formas de las fechas de un contrato):** Pydantic convierte por defecto en fecha un número
  (`1767225600`), ese número como texto o una fecha con hora (`"2026-01-01T00:00:00"`). ¿Se admiten? Suposición:
  no, como en P-29: solo un texto con la forma exacta `AAAA-MM-DD`, sin espacios, y que sea una fecha que exista.
  Lo demás da 422. Dependen de ella CA-117, CA-180 y CA-232.
- [x] **P-35 (valores del salario):** ¿se admite un salario enviado como texto (`"24000.5"`) o como booleano, y
  cuántos decimales puede tener? Suposición: solo un número JSON, entero o decimal, finito y mayor que cero;
  cualquier otro valor da 422, como en P-29. No hay límite de decimales ni redondeo: se guarda y se devuelve el
  número recibido, con la precisión de un `float`. Tampoco hay un máximo propio. Dependen de ella CA-124, CA-125,
  CA-126, CA-164 y CA-180.
- [x] **P-36 (varios errores a la vez al listar contratos):** ¿qué se responde si el empleado no existe y además la
  consulta no es válida? Suposición: 422, y el 404 solo si la consulta es correcta: el mismo orden que al
  registrar. Dependen de ella CA-142, CA-145, CA-165 y CA-217.
- [x] **P-37 (qué fecha es "hoy"):** ¿con qué fecha se decide si un contrato ha vencido? Suposición: la fecha local
  del equipo donde se ejecuta la API, no la UTC, tomada en cada consulta y no al arrancar. Dependen de ella CA-151
  y CA-152. Un test no distingue la fecha local de la UTC cuando coinciden: eso se comprueba revisando el código en
  el paso 7.
- [x] **P-38 (contratos incoherentes en el fichero):** ¿qué se hace si el fichero trae, por ejemplo porque se editó
  a mano, un contrato de un empleado que no existe, un `id_contrato` repetido o un contrato con datos no válidos?
  Suposición: el fichero está dañado (P-07) y la API no arranca. Al cargar se exige lo mismo que al registrar
  (RN-22), salvo que el empleado esté activo: un contrato de un empleado de baja es válido, porque la baja conserva
  sus contratos. Decisión sobre `fecha_fin`: si falta en el fichero, equivale a `null`, igual que al registrar
  (P-33): vale con `indefinido`, y con `temporal` o `prácticas` el fichero está dañado. Los otros cinco campos son
  obligatorios. Dependen de ella CA-135, CA-137, CA-138, CA-139, CA-146 y CA-224. *Precisada por P-42 para
  la marca de anulado, que es opcional (sprint 5).* *Precisada por P-47 (sprint 6), hoy P-57: la exigencia sigue, pero en la base de datos no
  puede faltar ninguna columna, tampoco `fecha_fin` ni `anulado`.*
- [x] **P-39 (casos especiales de `vencidos`):** ¿se trata como `activo` en el listado de empleados? Suposición: sí.
  Vacío se rechaza con 422 (P-23), repetido cuenta solo el último valor (P-24) y se admiten las formas equivalentes
  de los booleanos, como `1` y `0` (P-25). Dependen de ella CA-158, solo en el caso vacío, CA-159 y CA-160. *Ampliada al
  filtro `anulados` por decisión del humano, HU-13-C12, HU-13-C21 y HU-14-C13 (sprint 5): CA-214 a CA-216 y CA-240 a
  CA-242.*
- [x] **P-40 (rutas y nombres nuevos):** el humano ya aceptó `GET /contratos` para la consulta entre fechas; los criterios
  no fijan lo demás. Suposición: `GET`, `PUT` y `DELETE /contratos/{id_contrato}` para consultar, corregir y anular, y
  `GET /contratos/solapados` para los solapes, que nunca se confunde con un `id_contrato`. Parámetros: `fin_desde` y
  `fin_hasta`, que dejan claro que se mira la fecha de fin; `anulados`, como `vencidos`, y `nombre` en `GET /empleados`.
  Al consultar un contrato por su id, un parámetro en la consulta se ignora, como al consultar un empleado. Dependen de
  ella todos los CA que usan esas rutas y parámetros; la citan CA-168, CA-192, CA-210, CA-225, CA-244, CA-270
  y CA-278.
- [x] **P-41 (respuestas al consultar, corregir y anular un contrato):** los criterios no fijan los códigos ni los mensajes.
  Suposición, como en P-27, P-28 y P-31: 200 con el contrato completo; 404 con `Contrato no encontrado` si no existe, y 409
  con `El contrato está anulado` al corregir uno anulado. Si coinciden varios errores al corregir, el primero de este
  orden: 400, 422, 404 y 409. Dependen de ella CA-168, CA-169, CA-173, CA-182, CA-184, CA-185, CA-192, CA-195, CA-201 a
  CA-203, CA-303, CA-311 y CA-312.
- [x] **P-42 (valores de la marca en el fichero):** *Sustituida por P-47 (sprint 6).* HU-13-C11 da por dañado un fichero cuya marca no es verdadero ni falso.
  ¿Y `null`, `1` o `"true"`? Suposición: también, porque solo valen los booleanos JSON `true` y `false`, como en P-29. Para
  un contrato sin anular basta con que la marca falte. Un `null` no equivale a que falte, a diferencia de `fecha_fin`,
  donde sí tiene significado. Dependen de ella CA-220 y CA-221.
- [x] **P-43 (fechas al revés en la consulta):** si `fin_desde` es posterior a `fin_hasta`, ¿a qué dato se atribuye el error?
  Suposición: a la segunda fecha, con `loc` `["query", "fin_hasta"]`, como la `fecha_fin` anterior a la de inicio (RN-22).
  Solo se comprueba si las dos son válidas. Dependen de ella CA-231 y CA-243.
- [x] **P-44 (qué letras son equivalentes al buscar por nombre):** HU-15 fija las tildes, la ñ, la diéresis, la cedilla y los
  demás signos que se añaden a una letra. Suposición para lo que no dice:
  - da igual que el carácter esté guardado o se busque compuesto o descompuesto en Unicode;
  - una letra con trazo o unida, que Unicode no separa en letra y signo, es una letra distinta: `sorensen` no encuentra a
    `Sørensen`, ni `l` a `ł`;
  - las mayúsculas se comparan con el plegado de Unicode, así que `weiss` encuentra a `Weiß`;
  - los espacios interiores cuentan tal cual: `ana lopez`, con un espacio, no encuentra un nombre guardado con dos;
  - buscar solo un signo suelto, sin letra, se rechaza como si estuviera vacío, porque si no encontraría a todos.

  Ningún texto de la URL, tampoco con bytes que no son UTF-8, puede causar un 500: se comprueba en el paso 7. Dependen de
  ella CA-247, CA-252, solo en el caso `U+0301`, CA-261, CA-279 y CA-280.
- [x] **P-45 (campos de un solape):** HU-16-C11 fija los datos, pero no sus nombres. Suposición: `id_empleado`,
  `id_contrato_menor`, `id_contrato_mayor`, `primer_dia` y `ultimo_dia`, siempre los cinco. No se llaman `fecha_inicio` y
  `fecha_fin` para no confundirlos con las del contrato. Dependen de ella los CA de solapes que comprueban un aviso
  (CA-262, CA-263, CA-265, CA-268, CA-269 y CA-273 a CA-277).
- [x] **P-46 (creación del fichero de datos):** *Sustituida por P-56 (sprint 7).* Sustituye a P-06. Decisión del humano (HU-17-C8): si al arrancar no existe, se
  crea vacío en ese momento, con su carpeta si falta, no en la primera alta. Dependen de ella CA-28, CA-29 y CA-281.
- [x] **P-47 (cómo se guardan los datos y qué es un fichero dañado):** *Sustituida por P-57 (sprint 7).* Sustituye a P-07 y P-42. HU-17-C7 y HU-17-C9 a
  HU-17-C11 dicen qué es un daño, pero no cómo se guarda cada dato. Suposición: tablas y columnas con el nombre de los campos,
  y `activo` y `anulado` como 0 o 1, porque SQLite no tiene booleanos; cualquier otro valor, también `NULL`, es un daño. Está
  dañado lo que no cumple RN-35. Las restricciones de las tablas no se miran, solo las columnas y los datos. El aviso no
  cambia: un `ValueError` con el mensaje `Fichero de datos dañado: <ruta>`, que detiene el arranque. Dependen de ella CA-30,
  CA-33, CA-34, CA-40, CA-41, CA-137 a CA-139, CA-220, CA-224, CA-282, CA-283, CA-308 y CA-315.
- [x] **P-48 (tablas y columnas desconocidas):** sustituye a P-13 y P-19. ¿Está dañada una base de datos con otras tablas u
  otras columnas? Suposición: no, como hasta ahora con los campos desconocidos; se ignoran y no se ven en las respuestas. No se
  garantiza que se conserven. Un número no finito solo importa en `salario_anual`, donde es un daño. Sin CA propio: se
  comprueba en el paso 7. *Sigue en vigor con PostgreSQL (sprint 7).*
- [x] **P-49 (datos que no caben en SQLite):** *Sustituida por P-58 (sprint 7).* Sustituye a P-22. El mayor entero que admite SQLite es 9223372036854775807. Si un
  `id` guardado a mano ya es ese, ¿qué responde un alta válida? Suposición: lo mismo que decidió el humano en P-22, 500 sin
  guardar nada. Vale igual para el `id_contrato` y para un texto que supera el tamaño máximo de SQLite, unos mil millones de
  bytes, que no tiene CA. Depende de ella CA-305.
- [x] **P-50 (errores de arranque que no son un daño):** *Sustituida por P-59 (sprint 7).* HU-17-C15 y HU-17-C16 piden un aviso con el fichero, sin fijar el
  texto. Suposición: un `OSError` con `No se puede crear el fichero de datos: <ruta>` o con
  `No se puede leer el fichero de datos: <ruta>`, distintos del de fichero dañado para no hacer pensar que se han perdido los
  datos. Si falla la creación, la carpeta recién creada PUEDE quedar, vacía. Dependen de ella CA-284 a CA-287.
- [x] **P-51 (el fichero se puede leer, pero no escribir):** HU-17-C12, HU-17-C14 y HU-17-C16 solo hablan de no poder leer. ¿Qué
  pasa si el fichero es de solo lectura o el bloqueo solo impide escribir? Suposición, propuesta por el `product-owner` a partir
  de HU-17-C2 y HU-17-C4: la API arranca, las consultas responden y solo falla el cambio, con el 500 de P-11 y sin guardar
  nada. Como los datos sí se pueden leer, un 404 o un 409 prevalecen sobre ese 500. Dependen de ella CA-299, CA-300, CA-311 y CA-312.
- [x] **P-52 (espera ante un bloqueo):** *Sustituida por P-60 (sprint 7).* ¿Falla en el acto o espera por si se libera? Suposición: espera lo que `sqlite3` espera
  por defecto, 5 segundos, y después falla. Así, un bloqueo breve no se nota; a cambio, mientras espera la API no atiende otras
  peticiones. Los CA no comprueban el tiempo. Dependen de ella CA-286, CA-295, CA-297, CA-299,
  CA-313 y CA-314.
- [x] **P-53 (daño con la API en marcha):** ¿falla una petición si el daño está en datos que no usa? El humano rechazó la
  suposición de la versión 6.0, que era comprobar el fichero entero en cada petición. Decisión: no falla. El fichero entero se
  comprueba solo al arrancar; con la API en marcha no se hace ninguna comprobación aparte, y una petición responde 500 solo si no
  puede leer o guardar los datos que necesita, o si esos datos no son válidos. Si el fichero se ha borrado, está bloqueado para
  leer o no hay permiso de lectura, responde siempre 500. Consecuencia aceptada: un daño en otros datos no se nota hasta que se
  usan o se vuelve a arrancar la API, y mientras tanto se pueden guardar cambios. Dependen de ella CA-294, CA-306 a CA-308 y
  CA-310.
- [x] **P-54 (datos que necesita cada petición):** P-53 y HU-17-C12 no los enumeran. Suposición: los de la tabla de la sección 5.
  Donde caben dos lecturas:
  - un listado necesita todas las filas entre las que busca, también las que los filtros dejan fuera;
  - corregir o actualizar una fila dañada da 500, no la repara, aunque se envíen todos sus datos;
  - un alta, o una actualización, necesita de los demás empleados solo el `id` y el `email`, y un registro, solo el
    `id_contrato` de los demás contratos: un `cargo` no válido de Luis no impide dar de alta a Eva. De esos datos solo importa
    que sean del tipo de la sección 4, porque únicamente se comparan.

  La alternativa es exigir que todas las filas de la tabla sean válidas también en esas altas, actualizaciones y registros,
  con más errores por daños que no les afectan. Dependen de ella CA-294, CA-306, CA-307, CA-309 y CA-310.
- [x] **P-55 (daños entre filas con la API en marcha):** un `id` repetido o un contrato de un empleado que no existe no están en
  una sola fila: solo se ven al comparar varias. ¿Los detecta una petición? Suposición: no, solo el arranque (hoy, RN-43). Por ejemplo,
  consultar un contrato cuyo empleado ha borrado otro programa devuelve el contrato. Detectarlos obligaría a leer datos que la
  petición no necesita, que es lo que P-53 descarta. Sin CA propio: se comprueba en el paso 7.
- [x] **P-56 (creación de las tablas):** sustituye a P-46. Decisión del humano (HU-18-C7): al arrancar, si no hay ninguna de las
  dos tablas, se crean vacías; si solo hay una, la API no arranca y no crea la otra. Llamada
  directamente, `storage.crear_tablas()` crea la que falte; al arrancar solo se usa si no hay ninguna (RN-42). Dependen de ella
  CA-28, CA-29, CA-281 y CA-325.
- [x] **P-57 (cómo se guardan los datos y qué es una base de datos dañada):** sustituye a P-47. Los tipos de las columnas los
  decidió el humano, y HU-18-C13, que los datos no válidos o una columna que falta impiden arrancar. Falta saber qué pasa si una
  columna está declarada con otro tipo, por ejemplo `INTEGER` en lugar de `BIGINT`. Suposición: no se comprueba el tipo
  declarado, solo que los valores que se leen sean del tipo de la sección 4. Una columna de otro tipo, sin filas, no impide
  arrancar. La recoge HU-18-C13. Dependen de ella CA-30, CA-33, CA-34, CA-41, CA-137 a CA-139, CA-220, CA-224, CA-282, CA-283,
  CA-308, CA-324 y CA-334.
- [x] **P-58 (datos que no caben en PostgreSQL):** sustituye a P-49. HU-18-C2 pide responder igual. El mayor entero de un
  `BIGINT` es 9223372036854775807, el mismo que en SQLite: si un `id` guardado a mano ya es ese, un alta válida da 500 sin guardar
  nada. Vale igual para el `id_contrato` y para un texto que supera el tamaño máximo de PostgreSQL, 1 GB, que no tiene CA. Depende
  de ella CA-305.
- [x] **P-59 (avisos de arranque):** sustituye a P-50. HU-18-C5 a C8, C13 y C14 piden avisos sin fijar el texto. Suposición: los de
  esta tabla, donde `<nombre>` es el nombre de la base de datos. El aviso de conexión es el mismo para todas las causas y no
  repite el error original, porque ese error puede incluir la contraseña si la dirección está mal escrita.

  | Caso | Error | Mensaje |
  |------|-------|---------|
  | `DATABASE_URL` falta o está vacía | `ValueError` | `Falta la variable DATABASE_URL o está vacía` |
  | No se puede conectar | `OSError` | `No se puede conectar con la base de datos: revisa DATABASE_URL y que PostgreSQL esté en marcha` |
  | No se pueden crear las tablas | `OSError` | `No se pueden crear las tablas en la base de datos: <nombre>` |
  | No se pueden leer las tablas | `OSError` | `No se puede leer la base de datos: <nombre>` |
  | Datos no válidos, o falta una tabla o una columna | `ValueError` | `Base de datos dañada: <nombre>` |

  La recogen HU-18-C7 y HU-18-C15. Dependen de ella CA-30, CA-282, CA-284, CA-286 y CA-318 a CA-322.
- [x] **P-60 (esperas):** sustituye a P-52. Decisión del humano (HU-18-C8, HU-18-C11 y HU-18-C14, y las decisiones técnicas): 5
  segundos como mucho para conectar y 5 para esperar a un bloqueo, al arrancar y en cada petición. Mientras espera, las demás
  peticiones también PUEDEN tener que esperar. Los CA que miden el tiempo dejan un margen. Dependen de ella CA-286, CA-295,
  CA-297, CA-299, CA-313, CA-314, CA-320, CA-321 y CA-326.
- [x] **P-61 (de dónde se lee la dirección):** HU-18-C4 no dice en qué carpeta está `.env` ni qué se hace con las demás opciones de
  una dirección. Suposición: el `.env` de la carpeta desde la que se arranca la API, sin buscar en otras; con los comandos de
  `AGENTS.md`, la del proyecto. Una dirección formada solo por espaciado cuenta como vacía. Las opciones que lleve la dirección
  se respetan, salvo el tiempo de espera para conectar y ante un bloqueo, que son siempre los de P-60. La recogen HU-18-C4 y
  HU-18-C5. Dependen de ella CA-300, CA-316 a CA-319, CA-321 y CA-326.
- [x] **P-62 (cuándo son la misma base de datos):** HU-18-C12 para la suite si `TEST_DATABASE_URL` y `DATABASE_URL` apuntan a la
  misma. Suposición: lo son si coinciden el servidor, el puerto (5432 si falta) y el nombre de la base de datos, aunque cambien el
  usuario o la contraseña; `localhost`, `127.0.0.1` y `::1` cuentan como el mismo servidor. Se comparan las direcciones, sin
  conectarse a la de `DATABASE_URL`, así que no se detecta el mismo servidor escrito con otros dos nombres distintos. Si
  `DATABASE_URL` falta, no hay nada que comparar y la suite sigue. La recoge HU-18-C12. Dependen de ella CA-332 y
  CA-335.
- [x] **P-63 (parar PostgreSQL en los tests):** la suite no puede parar el servidor del humano. Suposición: "PostgreSQL está parado"
  se simula con un puerto en el que no escucha nadie. La parada de verdad (HU-18-C3 y HU-18-C9) la comprueba el humano una vez, a
  mano, durante el paso 7: parar PostgreSQL con la API en marcha, hacer una consulta, volver a arrancarlo y comprobar que los
  datos siguen ahí. Dependen de ella CA-292, CA-301 y CA-327.

## 10. Historial de cambios

| Versión | Fecha | Cambio | CA afectados |
|---------|-------|--------|--------------|
| 1.0 | 2026-12-27 | Sprint 01: alta de empleados (HU-01), consulta por id (HU-02) y recuperación de los datos al arrancar (HU-03) | Nuevos: CA-01…CA-19 (HU-01), CA-20…CA-23 (HU-02), CA-24…CA-34 (HU-03). Modificados: ninguno. Eliminados: ninguno |
| 1.1 | 2026-12-27 | Sprint 01 (HU-01, HU-03): el humano decide P-01 a P-07. Cambian P-02 (email entero en minúsculas) y P-03 (nombre sin espaciado al principio ni al final), y con ellas RN-02, RN-04, RN-07 y RN-09. Se abre P-08 | Nuevos: CA-35 y CA-36 (HU-01), CA-37 y CA-38 (HU-03). Modificados respecto a la 1.0: CA-18 y CA-19 (HU-01), que siguen siendo Nuevos en el sprint. Eliminados: ninguno |
| 1.2 | 2026-12-27 | Sprint 01 (HU-01, HU-02, HU-03): correcciones de la revisión del plan. RN-07 exceptúa la unicidad del email, la sección 4 define email válido y P-03 define el espaciado. El humano aprueba P-08. Se abre P-09 | Nuevos: CA-39 (HU-02), CA-40 y CA-41 (HU-03). Modificados respecto a la 1.1: CA-30 (HU-03), que sigue siendo Nuevo en el sprint. Eliminados: ninguno |
| 1.3 | 2026-12-27 | Sprint 01 (HU-01, HU-02, HU-03): correcciones del KO-1 y de los avisos del `qa-tester`. Se crean RN-12 (texto no codificable) y RN-13 (guardado seguro), y se completan RN-02 y RN-07. El humano decide P-12, P-13 y P-14. Se abren P-10 y P-11 | Nuevos: CA-42…CA-47 y CA-49 (HU-01), CA-48 y CA-50 (HU-03). Modificados: ninguno. Eliminados: ninguno |
| 1.4 | 2026-12-27 | Sprint 01 (HU-01, HU-03): correcciones de la segunda revisión del plan. Se corrige el ejemplo de RN-12, RN-13 distingue el fallo de la interrupción y deja fuera el corte de luz, y RN-07 y P-13 precisan el texto no codificable en el fichero. El humano aprueba P-10 y P-11 | Nuevos: CA-51 y CA-52 (HU-01). Modificados respecto a la 1.3: CA-49 (HU-01), que sigue siendo Nuevo en el sprint. Eliminados: ninguno |
| 1.5 | 2026-12-27 | Sprint 01 (HU-01): se reabre la spec por dos errores que encontró el `desarrollador`: el alta daba 500 con números no finitos y con cuerpos que no son UTF-8 enviados sin `Content-Type` JSON. Se crea RN-14, P-15 sustituye a P-10 y se abren P-15, P-16 y P-17 | Nuevos: CA-53…CA-59 (HU-01). Modificados: ninguno. Eliminados: ninguno |
| 1.6 | 2026-12-27 | Sprint 01 (HU-01): correcciones de la tercera revisión del plan. RN-14 y P-16 describen lo que hace FastAPI con cada cuerpo, también en UTF-16 y UTF-32; RN-14 incluye las listas con números no finitos como cuerpo entero, y RN-02 rechaza el email que deja de ser válido en minúsculas, que daba 500. El humano aprueba P-15, P-16 y P-17 | Nuevos: CA-60 y CA-61 (HU-01). Modificados respecto a la 1.5: CA-45, CA-46 y CA-52 (HU-01), solo la referencia a P-15, y CA-55 (HU-01), con el caso `[NaN]`; los cuatro siguen siendo Nuevos en el sprint. Eliminados: ninguno |
| 1.7 | 2026-12-27 | Sprint 01 (HU-01, HU-03): correcciones del KO-2 y de los avisos W-7, W-8 y W-9 del `qa-tester`. Se documenta el comportamiento actual, sin cambiar código ni tests. Se crea RN-15 (límites de lectura) y se precisan RN-02, RN-05, RN-07, RN-11, RN-14, el glosario y los errores de la sección 5.1. El humano decide P-18, P-19 y P-20 | Nuevos: ninguno. Modificados: ninguno. Eliminados: ninguno |
| 1.8 | 2026-12-27 | Sprint 01 (HU-01, HU-02, HU-03): se documentan dos casos límite del comportamiento actual, sin cambiar código ni tests: el 422 al consultar un `id` que supera un límite de lectura y el 500 del alta cuyo `id` no se puede escribir. Se precisan RN-01, RN-06, RN-13, RN-15, P-05, P-11, P-18, P-19 y los errores de las secciones 5.1 y 5.2. El humano decide P-21 y P-22 | Nuevos: ninguno. Modificados: ninguno. Eliminados: ninguno |
| 2.0 | 2026-12-27 | Sprint 02: listado de empleados (HU-04) y filtros por cargo y por activo (HU-05), con el endpoint de la sección 5.3. Se crean RN-16 y RN-17 y se abren P-23 a P-26 | Nuevos: CA-62…CA-65 (HU-04), CA-66…CA-74 (HU-05). Modificados: ninguno. Eliminados: ninguno |
| 2.1 | 2026-12-27 | Sprint 02 (HU-05): correcciones de la revisión del plan. El humano aprueba P-23, P-24 y P-25 y decide P-26: un parámetro desconocido en `GET /empleados` se rechaza con 422, en lugar de ignorarse. Cambian con ella RN-17 y la sección 5.3. El humano aprueba la spec | Nuevos: CA-75 (HU-05). Modificados respecto a la 2.0: CA-66 y CA-73 (HU-05), con el cuerpo exacto, y CA-72 (HU-05), solo la referencia a P-25, que se quita; los tres siguen siendo Nuevos en el sprint. Eliminados: ninguno |
| 3.0 | 2026-12-27 | Sprint 03: actualización (HU-06) y baja (HU-07) de un empleado, con los endpoints de las secciones 5.4 y 5.5. Se crean RN-18 y RN-19, se amplían a ellas RN-02, RN-04, RN-05, RN-08, RN-13, RN-15 y P-04, y RN-17 recoge P-24. Se abren P-27 a P-30. Además, los tres pendientes de HU-05: la referencia de CA-75 y los CA de P-24 y P-25, que la API ya cumple | Nuevos: CA-76 y CA-77 (HU-05), CA-78…CA-95 (HU-06), CA-96…CA-103 (HU-07). Modificados: CA-75 (HU-05), solo la referencia, que pasa a HU-05-C8. Eliminados: ninguno |
| 3.1 | 2026-12-27 | Sprint 03 (HU-06): correcciones de la revisión del plan. El humano aprueba P-27 a P-30 como están escritas, recogidas las tres últimas en HU-06-C12, HU-06-C13 y HU-06-C14. P-27 y P-30 citan todos los CA que dependen de ellas, y la sección 7 precisa "queda como estaba" para Marta. El humano aprueba la spec | Nuevos: CA-104 (HU-06). Modificados respecto a la 3.0: CA-84 (HU-06), con los casos de Marta y la referencia a HU-06-C13; CA-86 (HU-06), solo la referencia a HU-06-C12; CA-87 (HU-06), con el `loc` del error y la referencia a HU-06-C12, y CA-91 (HU-06), con la consulta posterior; los cuatro siguen siendo Nuevos en el sprint. Eliminados: ninguno |
| 4.0 | 2026-12-27 | Sprint 04: registro de contratos (HU-08), listado (HU-09) y filtro de vencidos (HU-10), con el modelo `Contrato` y los endpoints de las secciones 5.6 y 5.7. RN-20 sustituye a RN-07: el fichero admite contratos. Se crean RN-21 a RN-25, se amplían a los contratos RN-08, RN-09, RN-11, RN-13, RN-15, P-04, P-07 y P-26, y la sección 8 añade `storage.hoy()`. Se abren P-31 a P-39. Además, las referencias pendientes de HU-06 y HU-07, también en P-11 y P-15 | Nuevos: CA-105…CA-139 (HU-08), CA-140…CA-146 (HU-09; CA-141, también HU-08), CA-147…CA-161 (HU-10). Modificados, solo la referencia: CA-11 (HU-01), CA-33, CA-34, CA-37, CA-38 y CA-41 (HU-03), CA-79 (HU-06) y CA-98 (HU-07), de RN-07 a RN-20; CA-78 (HU-06), a HU-06-C15; CA-89…CA-93 (HU-06), a P-27; CA-96 y CA-101 (HU-07), a HU-07-C5. Eliminados: ninguno |
| 4.1 | 2026-12-27 | Sprint 04 (HU-08, HU-09, HU-10): el humano aprueba P-31 a P-39 como están escritas y que RN-20 sustituya a RN-07. Los CA citan los criterios que las recogen (HU-08-C21 a HU-08-C31, HU-09-C6 y HU-10-C10 a HU-10-C14) y se añaden los que faltaban. No cambia ningún comportamiento | Nuevos: CA-162, CA-163, CA-164 y CA-166 (HU-08), CA-165 (HU-10). Modificados respecto a la 4.0, solo la referencia: CA-111…CA-113, CA-117…CA-119, CA-124…CA-126, CA-135 y CA-137…CA-139 (HU-08), CA-142, CA-145 y CA-146 (HU-09; CA-146, ahora también HU-08), CA-151, CA-152 y CA-158…CA-160 (HU-10); todos siguen siendo Nuevos en el sprint. Eliminados: ninguno |
| 4.2 | 2026-12-27 | Sprint 04 (HU-08): correcciones de la revisión del plan. El humano decide que, al cargar el fichero, una `fecha_fin` ausente en un contrato equivale a `null`, igual que al registrar. Se precisan con ello RN-20, P-33, P-38 y la sección 4. El humano aprueba la spec | Nuevos: CA-167 (HU-08). Modificados respecto a la 4.1: CA-139 (HU-08), con los casos de salario no finito `Infinity` y `1e999`, que sigue siendo Nuevo en el sprint. Eliminados: ninguno |
| 5.0 | 2026-12-28 | Sprint 05: consultar (HU-11), corregir (HU-12) y anular (HU-13) un contrato, contratos que terminan entre dos fechas (HU-14), búsqueda de empleados por nombre (HU-15) y contratos solapados (HU-16), con los endpoints de las secciones 5.8 a 5.12 y el esquema `Solape`. RN-28 sustituye a RN-20, RN-29 a RN-24, RN-30 a RN-25 y RN-32 a RN-17, y se amplía P-26, con los cambios que el humano aprobó el 2026-12-28. Se crean RN-26, RN-27, RN-31, RN-33 y RN-34, y se amplían RN-08, RN-13, RN-15, RN-21, RN-22, RN-23, P-04, P-38 y P-39. Se abren P-40 a P-45 | Nuevos: CA-168…CA-172 (HU-11), CA-173…CA-191 (HU-12), CA-192…CA-224 (HU-13), CA-225…CA-243 (HU-14), CA-244…CA-261 (HU-15), CA-262…CA-277 (HU-16). Modificados, solo la referencia a la regla sustituida: CA-11 (HU-01), CA-33, CA-34, CA-37, CA-38 y CA-41 (HU-03), CA-66…CA-77 (HU-05), CA-79 (HU-06), CA-98 (HU-07), CA-107, CA-133…CA-139, CA-166 y CA-167 (HU-08), CA-140, CA-141, CA-143, CA-144 y CA-146 (HU-09; CA-141 y CA-146, también HU-08), CA-147, CA-148, CA-150, CA-151, CA-153…CA-157 y CA-159…CA-161 (HU-10). Eliminados: ninguno |
| 5.1 | 2026-12-28 | Sprint 05 (HU-11, HU-12, HU-13, HU-15): el humano aprueba P-40 a P-45 como están escritas. Los CA citan los criterios que las recogen (HU-11-C5 a HU-11-C7, HU-12-C12 a HU-12-C14, HU-13-C24 a HU-13-C29 y HU-15-C13 a HU-15-C17) y se cubren los casos que faltaban. La sección 5.8 recoge lo que P-40 dice de los parámetros de la consulta, y P-16, P-23, P-24, P-26, P-33 a P-36, P-40 y P-44 citan también los CA del sprint que dependen de ellas. No cambia ningún comportamiento | Nuevos: CA-278 (HU-11), CA-279 y CA-280 (HU-15). Modificados respecto a la 5.0: CA-204 y CA-221 (HU-13) y CA-261 (HU-15), con casos nuevos y su referencia; solo la referencia, CA-169 y CA-172 (HU-11), CA-184, CA-190 y CA-191 (HU-12), CA-195, CA-199…CA-201, CA-203, CA-205, CA-207, CA-208 y CA-220 (HU-13), CA-247 y CA-252 (HU-15); todos siguen siendo Nuevos en el sprint. Eliminados: ninguno |
| 5.2 | 2026-12-28 | Sprint 05 (HU-13, HU-16): correcciones de la revisión del plan. CA-213 comprueba también que un contrato anulado que no ha vencido no aparece al pedir los no vencidos (HU-13-C6), y todos los CA que dependen de P-45 la citan. No cambia ningún comportamiento. El humano aprueba la spec | Nuevos: ninguno. Modificados respecto a la 5.1: CA-213 (HU-13), con el caso `vencidos=false` y la referencia a HU-13-C6; solo la referencia a P-45, CA-263, CA-265, CA-268, CA-269, CA-273 y CA-275…CA-277 (HU-16); todos siguen siendo Nuevos en el sprint. Eliminados: ninguno |
| 6.0 | 2026-12-28 | Sprint 06 (HU-17): los datos se guardan en una base de datos SQLite, sin copia en memoria, y las respuestas no cambian. RN-35 sustituye a RN-28, RN-36 a RN-09, RN-37 a RN-10, RN-38 a RN-11 y RN-39 a RN-13. Se crea RN-40 (fichero que deja de servir con la API en marcha) y se adaptan RN-01, RN-02, RN-15, RN-22, RN-23, RN-26, RN-27, el glosario y las secciones 1, 2, 4, 5, 7 y 8, con las tablas y sin `storage.reset()` ni `storage.cargar()`. P-46 sustituye a P-06, P-47 a P-07 y P-42, P-48 a P-13 y P-19, y P-49 a P-22; se amplía P-11 y se precisan P-18, P-33 y P-38. P-46 ya la decidió el humano; se abren P-47 a P-53. HU-08-C8 y HU-13-C10 dejan de aplicarse, porque no hay datos que migrar | Nuevos: CA-281…CA-305 (HU-17). Modificados: CA-29, CA-30, CA-33, CA-34, CA-40 y CA-41 (HU-03, HU-17), CA-137…CA-139 (HU-08, HU-17), CA-204 y CA-220 (HU-13) y CA-224 (HU-08, HU-13); solo la referencia, CA-10, CA-11 y CA-49 (HU-01), CA-24, CA-26…CA-28, CA-32, CA-37, CA-38 y CA-48 (HU-03), CA-79, CA-80 y CA-95 (HU-06), CA-98, CA-99 y CA-102 (HU-07), CA-107, CA-108, CA-131 y CA-133…CA-135 (HU-08), CA-141, CA-143 y CA-146 (HU-09), CA-175, CA-176 y CA-190 (HU-12), CA-193, CA-194, CA-199, CA-206…CA-208, CA-222 y CA-223 (HU-13). Eliminados: CA-25, CA-31 y CA-50 (HU-03), CA-136, CA-166 y CA-167 (HU-08), CA-219 y CA-221 (HU-13) |
| 6.1 | 2026-12-28 | Sprint 06 (HU-17): el humano acepta P-47 a P-52 como están escritas y rechaza la suposición de P-53, que queda con su decisión: el fichero entero solo se comprueba al arrancar, y una petición falla solo por los datos que necesita. Cambian con ella RN-40 y la sección 5, que enumera esos datos. RN-40 recoge también la espera de P-52 y que un 404 o un 409 prevalecen si solo falla la escritura (P-51). Los CA citan los criterios HU-17-C17 a HU-17-C20. Se abren P-54 y P-55 | Nuevos: CA-306…CA-314 (HU-17). Modificados respecto a la 6.0: CA-294 (HU-17), con las peticiones que necesitan los contratos en lugar de `GET /empleados`; solo la referencia, CA-30 (HU-03, HU-17), que sigue siendo Modificado en el sprint, y CA-284, CA-286, CA-295, CA-299 y CA-300 (HU-17), que siguen siendo Nuevos, como CA-294. Eliminados: ninguno |
| 6.2 | 2026-12-28 | Sprint 06 (HU-17): correcciones de la revisión del plan. RN-40 limita el "siempre 500" de un fichero cortado al que le falta al menos una página entera. RN-39 recoge que, si un guardado falla y no se puede deshacer, SQLite recupera los datos anteriores al volver a abrir el fichero, y RN-40 lo cita. El humano acepta P-54 y P-55 como están escritas, junto con HU-17-C15 y HU-17-C17 a HU-17-C20 | Nuevos: CA-315 (HU-17), un texto que no es UTF-8 al arrancar. Modificados respecto a la 6.1: CA-299 (HU-17), con el bloqueo desde antes de arrancar, que sigue siendo Nuevo en el sprint. Eliminados: ninguno |
| 6.3 | 2026-12-28 | Sprint 06 (HU-17): RN-38 recoge una salvedad que acepta el humano, y RN-35 la cita: al arrancar puede no detectarse un corte de menos de una página si todas las filas siguen siendo válidas. El humano aprueba la spec | Nuevos: ninguno. Modificados: ninguno. Eliminados: ninguno |
| 7.0 | 2026-12-28 | Sprint 07 (HU-18): los datos se guardan en PostgreSQL, con la dirección en `DATABASE_URL`, y las respuestas no cambian, salvo el 422 de un nombre con el carácter nulo. RN-41 sustituye a RN-35, RN-42 a RN-37, RN-43 a RN-38, RN-44 a RN-39 y RN-45 a RN-40; RN-36 sigue en vigor, ampliada. Se crean RN-46 (configuración), RN-47 (carácter nulo, que precisa RN-04) y RN-48 (base de datos de los tests), y se adaptan RN-01, RN-15, RN-22, RN-27, el glosario y las secciones 1, 2, 4, 5, 7 y 8. P-56 sustituye a P-46, P-57 a P-47, P-58 a P-49, P-59 a P-50 y P-60 a P-52; siguen en vigor P-48, P-51 y P-53 a P-55. P-56, P-58 y P-60 ya las decidió el humano; se abren P-57, P-59 y P-61 a P-63 | Nuevos: CA-316…CA-333 (HU-18). Modificados: CA-28…CA-30, CA-33, CA-139, CA-220, CA-281, CA-284, CA-286, CA-290…CA-292, CA-300 y CA-301 (HU-18, además de su historia de origen); CA-204 (HU-13), solo la redacción; solo la referencia, CA-10, CA-11, CA-48 y CA-49, CA-34, CA-37, CA-38, CA-41, CA-79, CA-95, CA-98, CA-102, CA-107, CA-131, CA-133…CA-135, CA-137, CA-138, CA-141, CA-146, CA-175, CA-190, CA-193, CA-199, CA-206…CA-208, CA-222…CA-224, CA-282, CA-283, CA-294, CA-295, CA-297, CA-299 y CA-305…CA-314. Eliminados: CA-32 y CA-40 (HU-03), CA-285, CA-287…CA-289, CA-293, CA-296, CA-298 y CA-315 (HU-17), que trataban del fichero de SQLite |
| 7.1 | 2026-12-28 | Sprint 07 (HU-18): el humano aprueba P-57, P-59 y P-61 a P-63 como están escritas, las sustituciones de la 7.0 (RN-41 a RN-45 y P-56 a P-60) y las reglas nuevas RN-46 a RN-48. No cambia ningún comportamiento. La spec sigue en borrador hasta que la revise el `criticator` (`plan`) | Nuevos: ninguno. Modificados: ninguno. Eliminados: ninguno |
| 7.2 | 2026-12-28 | Sprint 07 (HU-18): los CA citan HU-18-C15 y comprueban lo que P-57, P-59, P-61 y P-62 precisan en HU-18-C4, C5, C12 y C13; lo de C7 ya lo comprobaba CA-284. No cambia ningún comportamiento | Nuevos: CA-334 y CA-335 (HU-18). Modificados respecto a la 7.1: CA-318, CA-319, CA-321, CA-326 y CA-332 (HU-18), con casos nuevos, que siguen siendo Nuevos en el sprint; solo la referencia, CA-320 y CA-322 (HU-18), que siguen siendo Nuevos, y CA-30, CA-282, CA-284, CA-286 y CA-300, que siguen siendo Modificados. Eliminados: ninguno |
| 7.3 | 2026-12-28 | Sprint 07 (HU-18): correcciones de la revisión del plan. CA-332 prueba también que falta `TEST_DATABASE_URL`, y CA-321, que el límite para conectar es total con dos servidores. CA-328 cubre HU-17-C6, que se quedó sin CA al eliminar CA-288 y CA-289: si la API se interrumpe, PostgreSQL deshace la transacción igual que si se corta la conexión. P-56 ya no cita `AGENTS.md`, y el humano mantiene CA-325. La sección 4 recoge las claves primarias y la ajena, que ya tenían las tablas. No cambia ningún comportamiento. El humano aprueba la spec | Nuevos: ninguno. Modificados respecto a la 7.2: CA-321 y CA-332 (HU-18), con un caso nuevo cada uno; solo la referencia, CA-325 (HU-18), a P-56, y CA-328 (HU-18), a HU-17-C6; los cuatro siguen siendo Nuevos en el sprint. Eliminados: ninguno |
