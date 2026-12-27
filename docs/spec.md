# SPEC — Directorio de empleados

**Versión:** 3.1
**Estado:** Aprobada (2026-12-27)
**Última actualización:** 2026-12-27

## 1. Objetivo

API REST para que el responsable de personal administre el directorio de empleados de la empresa.
Permite dar de alta empleados, consultarlos por su id, listarlos con filtros o sin ellos, actualizarlos,
darlos de baja sin borrarlos y recuperarlos al volver a arrancar la API, porque los datos se guardan en un
fichero JSON.

## 2. Alcance

### Incluido

- Alta de un empleado, con validación de sus datos (HU-01).
- Consulta de un empleado por su id (HU-02).
- Listado de los empleados, ordenado por id (HU-04), con filtro por cargo, por activo o por los dos (HU-05).
- Actualización de todos los datos de un empleado, salvo su id (HU-06).
- Baja lógica de un empleado, que sigue en el directorio (HU-07).
- Guardado en `db/empleados.json` tras cada alta, actualización y baja (HU-01, HU-06, HU-07) y carga al
  arrancar (HU-03).

### Fuera de alcance

El resto del enunciado está en `docs/backlog.md` y se especificará en su sprint:

- Contratos (HU-08, HU-09, HU-10).

También queda fuera borrar empleados de forma definitiva, actualizar solo algunos datos sin enviar los demás
(HU-06-C8), proteger el fichero de datos ante un corte de luz (RN-13) y, en el listado, buscar por
nombre o email, elegir el orden y repartirlo en páginas, porque no lo pide el enunciado.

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
| Carácter de espaciado | Todo carácter para el que `str.isspace()` de Python es verdadero: espacio, tabulador, salto de línea, retorno de carro, espacio de no separación (U+00A0) y los demás que cumplen esa condición |
| Texto no codificable | Texto que no se puede codificar en UTF-8 porque contiene un sustituto Unicode suelto (U+D800 a U+DFFF), por ejemplo el escape JSON `\ud800`. Una pareja válida, como `\ud83d\ude00`, forma un solo carácter y sí se puede codificar |
| Número no finito | `NaN`, `Infinity`, `-Infinity` o un número que desborda, como `1e999`, escritos sin comillas en el JSON. No son JSON estándar, pero se aceptan al leer tanto el cuerpo de un alta o de una actualización (RN-14, RN-18) como el fichero de datos (RN-07). Entre comillas son texto normal |
| Fichero de datos | Fichero JSON indicado por `storage.RUTA_DB` |
| Arrancar | Inicio de la aplicación, antes de atender peticiones |

## 4. Modelo de datos

### Empleado

| Campo | Tipo | Obligatorio | Por defecto | Restricciones | Descripción |
|-------|------|-------------|-------------|---------------|-------------|
| `id` | int | Sí (generado) | — | > 0, único (RN-01) | Identificador |
| `nombre` | str | Sí | — | Al menos un carácter que no sea de espaciado; en el alta y en la actualización se recorta (RN-04); sin texto no codificable (RN-12) | Nombre |
| `email` | str | Sí | — | Email válido, único; en el alta y en la actualización se pasa a minúsculas (RN-02) | Correo electrónico |
| `cargo` | enum (str) | Sí | — | Exactamente `desarrollador`, `analista`, `manager` o `soporte` | Puesto |
| `activo` | bool | Sí (generado en el alta; se envía en la actualización) | `true` en el alta (RN-03) | En la actualización, el booleano JSON `true` o `false` (P-29) | Si está activo o de baja |

Un email es válido si lo acepta `EmailStr` de Pydantic, sin más reglas que la de RN-12 y, solo en el alta y en
la actualización, la de seguir siendo válido en minúsculas (RN-02). En las dos se guarda el email que
devuelve `EmailStr`, pasado entero a minúsculas (RN-02, P-09). Al cargar el fichero, `EmailStr` solo decide
si el email es válido: se conserva el texto del fichero, no el que devuelve `EmailStr` (RN-09).

### Esquemas de la API

| Esquema | Uso | Campos |
|---------|-----|--------|
| `EmpleadoCrear` | Entrada en `POST /empleados` | `nombre`, `email`, `cargo` (todos obligatorios) |
| `EmpleadoActualizar` | Entrada en `PUT /empleados/{id}` | `nombre`, `email`, `cargo`, `activo` (todos obligatorios) |
| `Empleado` | Salida | `id`, `nombre`, `email`, `cargo`, `activo` |

## 5. Contrato de la API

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
  | 500 | No se puede escribir el fichero de datos (RN-13), también si es porque el `id` siguiente supera un límite de escritura (P-22) | El que da FastAPI por defecto, sin mensaje propio (P-11) |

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

- **Entrada:** dos filtros opcionales en la consulta (query params). Con cualquier otro parámetro, la consulta
  se rechaza (RN-17, P-26).

  | Parámetro | Tipo | Obligatorio | Por defecto | Restricciones |
  |-----------|------|-------------|-------------|---------------|
  | `cargo` | enum (str) | No | Sin filtro | Exactamente `desarrollador`, `analista`, `manager` o `soporte` |
  | `activo` | bool | No | Sin filtro | `true` o `false`, o una de las formas equivalentes de P-25 |

- **Respuesta OK:** `200 OK` → lista JSON de `Empleado`, ordenada por `id` de menor a mayor (RN-16). Si no
  hay ninguno que mostrar, `[]`.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 422 | `cargo` o `activo` tienen un valor no admitido (RN-17), también si está vacío (P-23) | Formato estándar de FastAPI (P-01) |
  | 422 | La consulta lleva un parámetro distinto de `cargo` y `activo` (RN-17, P-26) | Formato estándar de FastAPI (P-01), con `loc` `["query", "<parámetro>"]` |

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
  | 500 | No se puede escribir el fichero de datos (RN-13) | El que da FastAPI por defecto (P-11) |

### 5.5 `DELETE /empleados/{id}` — Dar de baja a un empleado

- **Entrada:** `id` (int) en la ruta, como en la sección 5.2. Sin cuerpo.
- **Respuesta OK:** `200 OK` → `Empleado` con `activo=false` (P-27), también si ya estaba de baja.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 422 | El `id` de la ruta no es válido, como en la sección 5.2 | Formato estándar de FastAPI |
  | 404 | No hay ningún empleado con ese `id` | `{"detail": "Empleado no encontrado"}` (P-01) |
  | 500 | No se puede escribir el fichero de datos (RN-13) | El que da FastAPI por defecto (P-11) |

## 6. Reglas de negocio

- **RN-01 (id):** el sistema asigna como `id` el mayor `id` del directorio más 1, contando a los
  empleados de baja, o 1 si el directorio está vacío. Un `id` nunca se reutiliza. Si ese `id` no se puede
  escribir por un límite, el alta falla al guardar (RN-13, P-22).
- **RN-02 (email único):** no puede haber dos empleados con el mismo email, sin distinguir mayúsculas
  y minúsculas, aunque uno esté de baja. Al actualizar un empleado, su propio email no cuenta como
  repetido, pero el de cualquier otro sí (P-30). En el alta y en la actualización, el email se pasa entero a
  minúsculas, y así se guarda y se devuelve (P-02). Si al pasarlo a minúsculas deja de ser válido, se rechaza
  con 422 y no se guarda nada (RN-06, RN-18): algunas letras, como `İ` (U+0130), ocupan más bytes en
  minúscula, y el email puede superar así los 254 bytes en UTF-8 que admite `EmailStr`. De los emails cargados del fichero se
  compara el texto tal cual está guardado, sin distinguir mayúsculas y minúsculas (P-14). "Pasar a
  minúsculas" y "sin distinguir mayúsculas y minúsculas" significan siempre aplicar `str.lower()` de
  Python: dos emails son el mismo si, tras aplicárselo a los dos, los textos son idénticos, sin ninguna
  otra equivalencia de Unicode (P-20). Por eso `ΟΔΟΣ@empresa.com`, que se guarda como
  `οδος@empresa.com`, con sigma final, y `οδοσ@empresa.com` son emails distintos.
- **RN-03 (activo en el alta):** todo empleado queda con `activo=true` al darlo de alta.
- **RN-04 (nombre):** en el alta y en la actualización se quitan todos los caracteres de espaciado del
  principio y del final del nombre, y así se guarda y se devuelve; los interiores no cambian (P-03). El
  nombre DEBE tener al menos un carácter que no sea de espaciado: si al quitarlos queda vacío, la petición se
  rechaza.
- **RN-05 (datos ignorados):** si el alta incluye `id` o `activo`, se ignoran, tengan el valor que
  tengan, y el alta no se rechaza. Cualquier otro campo desconocido también se ignora (P-04). En la
  actualización se ignoran igual el `id` y los campos desconocidos, pero no `activo` (RN-18). La única
  excepción es un valor que impide leer el cuerpo entero (RN-15).
- **RN-06 (alta rechazada):** un alta rechazada no guarda nada: `GET /empleados/{id}` con el `id` que
  le habría tocado devuelve 404 con `{"detail": "Empleado no encontrado"}`, o 422 si ese `id` supera un
  límite de lectura (P-21), y el fichero de datos queda como estaba.
- **RN-07 (formato del fichero de datos):** JSON en UTF-8 con un objeto que tiene dos listas,
  `empleados` y `contratos`. Cada elemento de `empleados` tiene los cinco campos de `Empleado`, todos
  obligatorios y con las restricciones de la sección 4, salvo la unicidad del `email`: no se comprueba al
  cargar, y un fichero con emails repetidos cumple el formato (P-07). Un `email` con mayúsculas o un
  `nombre` con espaciado al principio o al final también cumplen el formato (P-08). Un fichero con
  campos desconocidos también lo cumple, pero esos campos se pierden en el siguiente guardado (P-13); PUEDEN
  contener números no finitos, aunque no sean JSON estándar (P-19). No lo
  cumple un fichero con texto no codificable en cualquier parte, también en un campo desconocido, ni uno
  que no se puede leer por un límite, aunque la causa esté en un campo desconocido (RN-15). En
  esta versión `contratos` está vacía y se mantiene en el fichero al guardar.
- **RN-08 (guardado):** cada alta, actualización o baja aceptada se guarda en el fichero de datos antes de
  responder.
- **RN-09 (carga):** al arrancar, el directorio pasa a contener exactamente los empleados del fichero
  de datos, con los mismos valores: ni el `email` se pasa a minúsculas ni el `nombre` se recorta (P-08).
- **RN-10 (fichero inexistente):** si el fichero de datos no existe, la API arranca con el directorio
  vacío. El fichero se crea en la primera alta aceptada (P-06).
- **RN-11 (fichero dañado):** si el fichero de datos no es un JSON válido o no cumple RN-07, incluidos
  dos empleados con el mismo `id`, la API no arranca, avisa con un error que indica la ruta del
  fichero y no lo modifica (P-07). Un número no finito no hace por sí solo que el JSON deje de ser
  válido: en un campo desconocido se acepta (RN-07, P-19), y en uno de `Empleado` incumple el tipo de la
  sección 4.
- **RN-12 (texto no codificable):** si el `nombre`, el `email` o el `cargo` de un alta contienen texto no
  codificable, el alta se rechaza con 422 (P-15) y no guarda nada (RN-06). Se comprueba el texto tal como
  se recibe, antes de cualquier transformación: `"\"Eva \ud800\" <eva@empresa.com>"`, con el nombre entre
  comillas, también se rechaza como `email`, aunque `EmailStr` lo acepte y descarte el nombre (P-09). En
  los datos que se ignoran (RN-05), ese texto también se ignora y no provoca por sí solo el rechazo.
- **RN-13 (guardado seguro):** si un guardado falla con un error, el fichero de datos conserva completo el
  contenido anterior o, si no existía, sigue sin existir. Si el proceso termina de repente durante un
  guardado, el fichero contiene completo el contenido anterior o el nuevo, nunca queda vacío ni a medias;
  si no existía, sigue sin existir o contiene completo el nuevo. El corte de luz queda fuera de alcance.
  Un alta cuyo guardado falla no se acepta: el empleado tampoco queda en el directorio en memoria
  y su `id` sigue libre para la siguiente alta. Una actualización o una baja cuyo guardado falla tampoco se
  acepta: el empleado queda como estaba, también en el directorio en memoria. Si el guardado usa un
  fichero temporal, DEBE borrarlo cuando falla con un error; solo puede quedar si el proceso se interrumpe, y uno abandonado no impide
  los guardados siguientes. Todo esto vale también si el guardado falla porque el `id` siguiente supera un
  límite de escritura (P-22).
- **RN-14 (números no finitos y cuerpos que no son JSON):** si el `nombre`, el `email` o el `cargo` de un
  alta son un número no finito o una lista u objeto que lo contiene, o si el cuerpo entero es un número no
  finito o una lista que lo contiene, el alta se rechaza con 422 (P-15). En los datos que se ignoran
  (RN-05), ese número también se ignora y no provoca por sí solo el rechazo. Un alta sin `Content-Type`
  JSON se rechaza con 422, sean o no UTF-8 sus bytes (P-15). Con `Content-Type` JSON se deja lo que hace
  FastAPI (P-16): si no puede decodificar el cuerpo, 400; si lo decodifica pero no es JSON, 422; si lo
  decodifica y es JSON, aunque esté en UTF-16 o UTF-32, se valida como cualquier otra alta, salvo que supere
  un límite de lectura (RN-15). En todos los casos de rechazo no se guarda nada (RN-06).
- **RN-15 (límites de lectura):** si Python, FastAPI o Pydantic no pueden leer el cuerpo de un alta o de una
  actualización, el `id` de la ruta o el fichero de datos por sus propios límites, por ejemplo el de niveles
  anidados o el de cifras de un entero, se rechaza entero con el error que se indica aquí (P-18, P-21). Esta regla
  prevalece sobre las que mandan ignorar datos (RN-05, RN-14) o admiten campos desconocidos en el
  fichero (RN-07).
  - **En el alta y en la actualización, con `Content-Type` JSON:** si FastAPI no puede leer el cuerpo por un
    límite, se responde 400 con `{"detail": "There was an error parsing the body"}` y no se guarda nada
    (RN-06, RN-18), sea cual sea el campo que lo causa. Sin `Content-Type` JSON no se intenta leer y se
    aplica RN-14 (422).
  - **Al consultar, actualizar o dar de baja a un empleado:** si el `id` de la ruta es un entero que no
    se puede leer por un límite, se responde 422 con el formato estándar de FastAPI, no 404 (P-21).
  - **Al cargar el fichero de datos:** si no se puede leer por un límite, está dañado y se aplica RN-11: la
    API no arranca, avisa con el error de P-07 y no modifica el fichero.
  - **Cuándo no se aplica:** si el cuerpo, el `id` o el fichero sí se puede leer, valen las demás reglas sin
    excepción: lo que se ignora se ignora, un valor no válido da 422 y un `id` que no existe da 404.
  - **Qué no justifica:** solo permite los tres resultados anteriores. Un 500, un 422 que no se puede enviar
    (P-15), un alta o una actualización rechazada que guarda algo (RN-06, RN-18) o un
    fichero modificado o perdido (RN-11, RN-13) incumplen la spec, aunque los cause un límite.
  - **Única excepción al 500:** un alta válida da 500 si el `id` que le toca (RN-01) no se puede escribir en
    el fichero por un límite. Es un fallo al guardar, con todas las garantías de RN-13 (P-22). Solo ocurre si
    el fichero se editó a mano para poner un `id` en ese límite; ningún otro 500 causado por un límite se
    admite.
  - **Valores de los límites:** dependen de la versión de Python y de Pydantic y no son contrato. Como
    ejemplo, hoy un entero de más de 4300 cifras no se puede leer ni en el alta, ni en la ruta de una
    consulta, ni en el fichero, y el fichero tampoco admite más de 200 niveles en un campo desconocido.
- **RN-16 (listado):** sin filtros, el listado contiene a todos los empleados del directorio, activos y de
  baja. Con filtros o sin ellos, sale ordenado por `id`, de menor a mayor, sea cual sea el orden en que
  estén guardados.
- **RN-17 (filtros del listado):** con `cargo`, el listado contiene solo a los empleados con ese cargo,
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

## 7. Criterios de aceptación

Datos de ejemplo que usan los criterios:

| Nombre corto | Empleado guardado |
|--------------|-------------------|
| Ana | `{"id": 1, "nombre": "Ana López", "email": "ana@empresa.com", "cargo": "desarrollador", "activo": true}` |
| Luis | `{"id": 2, "nombre": "Luis Pérez", "email": "luis@empresa.com", "cargo": "analista", "activo": true}` |
| Marta | `{"id": 3, "nombre": "Marta Ruiz", "email": "marta@empresa.com", "cargo": "soporte", "activo": false}` |
| Eva | `{"nombre": "Eva Gil", "email": "eva@empresa.com", "cargo": "manager"}` (solo como datos de entrada) |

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
- `NaN`, `Infinity`, `-Infinity` y `1e999` se escriben en el cuerpo sin comillas. En CA-58 y CA-59, `\xff`
  y `\xfe` son un solo byte cada uno, con ese valor hexadecimal, y el resto del cuerpo es ASCII.
- Si no se dice otra cosa, el cuerpo se envía con `Content-Type: application/json`.
- "El email largo" de CA-61 tiene, en este orden: 20 letras `İ` (U+0130), `@`, tres grupos de 63 letras `a`
  seguidos cada uno de un punto, y `com`. En Python: `"\u0130" * 20 + "@" + ("a" * 63 + ".") * 3 + "com"`.
  Ocupa 236 bytes en UTF-8 y, en minúsculas, 256; el máximo es 254.
- "El guardado falla" significa que, mientras dura la petición, el sistema solo deja escribir los primeros
  50 bytes de cualquier fichero y después da un error de escritura, como con el disco lleno. Al terminar
  la petición se puede volver a escribir. El código de la respuesta, 500 (P-11), solo se comprueba en
  CA-49, CA-95 y CA-102; para recibirlo en un test hay que usar `TestClient(app, raise_server_exceptions=False)`. Si el
  sistema no permite ese límite de escritura (Windows), los tests que lo usan se omiten, sin afectar a los
  demás.
- "La API ha arrancado con X, Y y Z guardados, en ese orden" significa que el fichero de datos se prepara
  antes, con los empleados en ese orden, y se carga al arrancar con `storage.cargar()`. Es la única
  forma de tener empleados guardados en otro orden o con datos sin normalizar.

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
| CA-10 | `POST /empleados` · RN-08, RN-09 · HU-01-C6 | he dado de alta a Ana | paro la API, la vuelvo a arrancar y pido `GET /empleados/1` | recibo 200 y el cuerpo es exactamente el de Ana |
| CA-11 | `POST /empleados` · RN-07, RN-08 · HU-01-C6 | el directorio está vacío | doy de alta a Ana | el fichero de datos contiene exactamente `{"empleados": [<Ana>], "contratos": []}`, sin parar la API |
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
| CA-49 | `POST /empleados` · RN-08, RN-13 · P-11 · HU-01-C6 | la API ha arrancado con Ana, Luis y Marta guardados | envío el alta de Eva y el guardado falla; después pido `GET /empleados/4` y repito el alta de Eva sin que falle el guardado | recibo 500, después 404 con `{"detail": "Empleado no encontrado"}` y, por último, 201 con `id=4` |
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
| CA-66 | `GET /empleados` · RN-17 · HU-05-C1 | he dado de alta a Ana, a Luis y a Eva, esta con `cargo="desarrollador"` | pido `GET /empleados?cargo=desarrollador` | recibo 200 y el cuerpo es exactamente `[<Ana>, <Eva>]`, con Eva con `id=3`, `cargo="desarrollador"` y `activo=true` |
| CA-67 | `GET /empleados` · RN-17 · HU-05-C2 | la API ha arrancado con Ana, Luis y Marta guardados, en ese orden | pido `GET /empleados?activo=true` | recibo 200 y el cuerpo es exactamente `[<Ana>, <Luis>]` |
| CA-68 | `GET /empleados` · RN-17 · HU-05-C2 | la API ha arrancado con Ana, Luis y Marta guardados, en ese orden | pido `GET /empleados?activo=false` | recibo 200 y el cuerpo es exactamente `[<Marta>]` |
| CA-69 | `GET /empleados` · RN-17 · HU-05-C3 | he dado de alta a Ana y a Luis | pido `GET /empleados?cargo=manager` | recibo 200 y el cuerpo es `[]` |
| CA-70 | `GET /empleados` · RN-17 · P-01 · HU-05-C4 | he dado de alta a Ana | pido `GET /empleados?cargo=director` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "cargo"]` |
| CA-71 | `GET /empleados` · RN-17 · HU-05-C5 | la API ha arrancado con Ana, Luis y Marta guardados, en ese orden, y Marta con `cargo="desarrollador"` | pido `GET /empleados?cargo=desarrollador&activo=true` | recibo 200 y el cuerpo es exactamente `[<Ana>]` |
| CA-72 | `GET /empleados` · RN-17 · P-01 · HU-05-C6 | he dado de alta a Ana | pido `GET /empleados?activo=quizás` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "activo"]` |
| CA-73 | `GET /empleados` · RN-16, RN-17 · HU-05-C7 | la API ha arrancado con Marta (`id=3`), Luis (`id=2`) y Ana (`id=1`) guardados, en ese orden, y Marta con `cargo="desarrollador"` | pido `GET /empleados?cargo=desarrollador` | recibo 200 y el cuerpo es exactamente `[<Ana>, <Marta>]`, con Marta con `cargo="desarrollador"` |
| CA-74 | `GET /empleados` · RN-17 · P-01, P-23 · HU-05-C4, HU-05-C6 | he dado de alta a Ana | pido `GET /empleados?cargo=` y `GET /empleados?activo=` (un caso por filtro) | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "<filtro>"]` |
| CA-75 | `GET /empleados` · RN-17 · P-01, P-26 · HU-05-C8 | he dado de alta a Ana | pido `GET /empleados?puesto=analista` y `GET /empleados?cargo=analista&puesto=x` (un caso por consulta) | recibo 422, `detail` tiene un solo elemento y su `loc` es `["query", "puesto"]` |
| CA-76 | `GET /empleados` · RN-17 · P-24 · HU-05-C9 | la API ha arrancado con Ana, Luis y Marta guardados, en ese orden | pido `GET /empleados?cargo=analista&cargo=soporte` | recibo 200 y el cuerpo es exactamente `[<Marta>]` |
| CA-77 | `GET /empleados` · RN-17 · P-25 · HU-05-C10 | la API ha arrancado con Ana, Luis y Marta guardados, en ese orden | pido `GET /empleados?activo=1` y `GET /empleados?activo=0` (un caso por valor) | recibo 200 y el cuerpo es exactamente `[<Ana>, <Luis>]` con `1` y `[<Marta>]` con `0` |

### Actualización de un empleado

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), salvo que se
indique otra cosa.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-78 | `PUT /empleados/{id}` · RN-18 · P-27 · HU-06-C1, HU-06-C6 | — | actualizo a Ana con `cargo="manager"` y después pido `GET /empleados/1` | recibo 200 las dos veces y los dos cuerpos son exactamente el de Ana con `cargo="manager"` |
| CA-79 | `PUT /empleados/{id}` · RN-07, RN-08 · HU-06-C4 | — | actualizo a Ana con `cargo="manager"` | sin parar la API, el fichero de datos contiene exactamente `{"empleados": [<Ana>, <Luis>, <Marta>], "contratos": []}`, con Ana con `cargo="manager"` |
| CA-80 | `PUT /empleados/{id}` · RN-08, RN-09 · HU-06-C4 | he actualizado a Ana con `cargo="manager"` | paro la API, la vuelvo a arrancar y pido `GET /empleados/1` | recibo 200 y el cuerpo es exactamente el de Ana con `cargo="manager"` |
| CA-81 | `PUT /empleados/{id}` · RN-18 · P-01 · HU-06-C2 | — | actualizo a Ana con `email="ana-empresa"` o con `cargo="director"` (un caso por campo) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "<campo>"]` y Ana queda como estaba |
| CA-82 | `PUT /empleados/{id}` · RN-04, RN-18 · P-01 · HU-06-C7 | — | actualizo a Ana con `nombre=""` o con `nombre="   "` (un caso por valor) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "nombre"]` y Ana queda como estaba |
| CA-83 | `PUT /empleados/{id}` · RN-18 · P-01 · HU-06-C8 | — | actualizo a Ana sin `nombre`, sin `email`, sin `cargo` o sin `activo` (un caso por campo) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "<campo>"]` y Ana queda como estaba |
| CA-84 | `PUT /empleados/{id}` · RN-18 · P-01, P-29 · HU-06-C8, HU-06-C9, HU-06-C13 | — | actualizo a Ana con `activo` `"false"`, `0` o `null`, o a Marta con `activo` `"true"` o `1` (un caso por valor) | recibo 422, `detail` tiene un solo elemento, su `loc` es `["body", "activo"]` y el empleado queda como estaba |
| CA-85 | `PUT /empleados/{id}` · RN-18 · P-01 · HU-06-C3 | la API ha arrancado solo con Ana guardada | envío `PUT /empleados/2` con los datos de Eva y `activo=true`, y después pido `GET /empleados` | recibo 404 con `{"detail": "Empleado no encontrado"}`, el listado es exactamente `[<Ana>]` y el contenido del fichero es idéntico al de antes |
| CA-86 | `PUT /empleados/{id}` · P-01, P-28 · HU-06-C3, HU-06-C12 | — | envío `PUT /empleados/4` con los datos de Eva, `activo=true` y `email="ana@empresa.com"` | recibo 404 con `{"detail": "Empleado no encontrado"}` |
| CA-87 | `PUT /empleados/{id}` · P-01, P-28 · HU-06-C3, HU-06-C8, HU-06-C12 | — | envío `PUT /empleados/4` con los datos de Eva, sin `activo` | recibo 422, `detail` tiene un solo elemento y su `loc` es `["body", "activo"]` |
| CA-88 | `PUT /empleados/{id}` · RN-02, RN-18 · P-01 · HU-06-C5 | — | actualizo a Ana con `email="LUIS@empresa.com"` o con `email="MARTA@empresa.com"` (un caso por email) | recibo 409 con `{"detail": "Ya existe un empleado con ese email"}` y Ana queda como estaba |
| CA-89 | `PUT /empleados/{id}` · RN-02 · P-02 · HU-06-C6 | — | actualizo a Ana con `email="ANA@empresa.com"` y `cargo="manager"` | recibo 200 y el cuerpo es exactamente el de Ana con `cargo="manager"`, con `email="ana@empresa.com"` |
| CA-90 | `PUT /empleados/{id}` · RN-02, RN-04 · P-02, P-03 · HU-06-C1 | — | actualizo a Ana con `nombre=" Ana Ruiz "` y `email="Ana.Ruiz@EMPRESA.com"` | recibo 200 y el cuerpo es exactamente el de Ana con `nombre="Ana Ruiz"` y `email="ana.ruiz@empresa.com"` |
| CA-91 | `PUT /empleados/{id}` · RN-18 · HU-06-C9 | — | actualizo a Marta con `activo=true` o a Ana con `activo=false` (un caso por empleado), y después pido `GET /empleados/{id}` con su id | recibo 200 las dos veces y los dos cuerpos son exactamente el del empleado con el `activo` enviado |
| CA-92 | `PUT /empleados/{id}` · RN-05, RN-18 · HU-06-C10 | — | actualizo a Ana con `cargo="manager"` y un campo `id=7` en el cuerpo, y después pido `GET /empleados/7` | recibo 200 con exactamente el cuerpo de Ana con `cargo="manager"` e `id=1`, y después 404 |
| CA-93 | `PUT /empleados/{id}` · RN-05 · P-04 · HU-06-C11 | — | actualizo a Ana con `cargo="manager"` y un campo desconocido `apodo="Anita"`, y después pido `GET /empleados/1` | recibo 200 las dos veces, los dos cuerpos son exactamente el de Ana con `cargo="manager"` y el fichero de datos no contiene `apodo` |
| CA-94 | `PUT /empleados/{id}` · RN-12, RN-18 · P-15 · HU-06-C4 | — | actualizo a Ana con `nombre="Ana \ud800"` | recibo 422, `detail` tiene un solo elemento, con exactamente los campos `loc`, `msg` y `type`, `loc` es `["body", "nombre"]` y Ana queda como estaba |
| CA-95 | `PUT /empleados/{id}` · RN-08, RN-13 · P-11 · HU-06-C4 | — | actualizo a Ana con `cargo="manager"` y el guardado falla | recibo 500 y Ana queda como estaba |
| CA-104 | `PUT /empleados/{id}` · RN-02, RN-18 · P-01, P-30 · HU-06-C14 | la API ha arrancado con Ana y Luis guardados, en ese orden, y Luis con `email="ana@empresa.com"` | actualizo a Ana con `cargo="manager"` | recibo 409 con `{"detail": "Ya existe un empleado con ese email"}` y Ana queda como estaba |

### Baja de un empleado

En todos, la API ha arrancado con Ana, Luis y Marta guardados, en ese orden (Marta, de baja), salvo que se
indique otra cosa.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-96 | `DELETE /empleados/{id}` · RN-19 · P-27 · HU-07-C1 | — | envío `DELETE /empleados/1` y después pido `GET /empleados/1` | recibo 200 las dos veces y los dos cuerpos son exactamente el de Ana con `activo=false` |
| CA-97 | `DELETE /empleados/{id}` · RN-19 · P-08 · HU-07-C1 | la API ha arrancado solo con Ana guardada, con `nombre=" Ana López "` y `email="Ana@EMPRESA.com"` | envío `DELETE /empleados/1` | el fichero de datos contiene exactamente a Ana con ese mismo `nombre` y ese mismo `email`, y con `activo=false` |
| CA-98 | `DELETE /empleados/{id}` · RN-07, RN-08 · HU-07-C3 | — | envío `DELETE /empleados/1` | sin parar la API, el fichero de datos contiene exactamente `{"empleados": [<Ana>, <Luis>, <Marta>], "contratos": []}`, con Ana con `activo=false` |
| CA-99 | `DELETE /empleados/{id}` · RN-08, RN-09 · HU-07-C3 | he enviado `DELETE /empleados/1` | paro la API, la vuelvo a arrancar y pido `GET /empleados/1` | recibo 200 y el cuerpo es exactamente el de Ana con `activo=false` |
| CA-100 | `DELETE /empleados/{id}` · RN-19 · P-01 · HU-07-C2 | — | envío `DELETE /empleados/4` | recibo 404 con `{"detail": "Empleado no encontrado"}` y el contenido del fichero de datos es idéntico al de antes |
| CA-101 | `DELETE /empleados/{id}` · RN-19 · P-27 · HU-07-C4 | — | envío `DELETE /empleados/3` | recibo 200 y el cuerpo es exactamente el de Marta, con `activo=false` |
| CA-102 | `DELETE /empleados/{id}` · RN-08, RN-13 · P-11 · HU-07-C3 | — | envío `DELETE /empleados/1` y el guardado falla | recibo 500 y Ana queda como estaba |
| CA-103 | `DELETE /empleados/{id}` · P-05 · HU-07-C2 | — | envío `DELETE /empleados/abc` | recibo 422 |

### Arranque

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-24 | RN-09 · HU-03-C1 | el fichero de datos contiene a Ana, Luis y Marta | arranco la API y pido los `id` 1, 2 y 3 | recibo 200 en los tres y cada cuerpo es exactamente el empleado guardado |
| CA-25 | RN-09 · HU-03-C1 | el fichero de datos contiene a Ana, Luis y Marta, y la API ya ha arrancado | se cargan otra vez los datos con `storage.cargar()` y doy de alta a Eva | la lista `empleados` del fichero tiene exactamente cuatro elementos, con `id` 1, 2, 3 y 4 |
| CA-26 | RN-01, RN-09 · HU-03-C2 | el fichero de datos contiene a Ana, a Luis y a Marta con `id=5` en lugar de 3 | arranco la API y doy de alta a Eva | recibo 201 con `id=6` |
| CA-27 | RN-08, RN-09 · HU-03-C2 | el fichero de datos contiene a Ana, Luis y Marta | arranco la API y doy de alta a Eva | el fichero sigue conteniendo a Ana, Luis y Marta sin cambios, además de a Eva |
| CA-28 | RN-10 · HU-03-C3 | el fichero de datos no existe | arranco la API y pido `GET /empleados/1` | la API arranca y recibo 404 con `{"detail": "Empleado no encontrado"}` |
| CA-29 | RN-10 · P-06 · HU-03-C3 | el fichero de datos no existe y la API ha arrancado | doy de alta a Ana | recibo 201 con `id=1` y el fichero existe y contiene a Ana |
| CA-30 | RN-11 · P-07 · HU-03-C4 | el fichero de datos está cortado: `{"empleados": [{"id": 1, "nombre": "Ana` | arranco la API | el arranque falla con el `ValueError` y el mensaje de CA-31, y la API no atiende peticiones |
| CA-31 | RN-11 · P-07 · HU-03-C4 | el fichero de datos está cortado, como en CA-30 | se llama a `storage.cargar()` | lanza `ValueError` con el mensaje `Fichero de datos dañado: <ruta>`, donde `<ruta>` es `storage.RUTA_DB` |
| CA-32 | RN-11 · HU-03-C4 | el fichero de datos está cortado, como en CA-30 | intento arrancar la API | el contenido del fichero es idéntico al de antes |
| CA-33 | RN-07, RN-11 · P-07 · HU-03-C4 | el fichero de datos es un JSON válido, pero a Ana le falta el campo `email` | se llama a `storage.cargar()` | lanza `ValueError` con el mensaje de CA-31 |
| CA-34 | RN-07, RN-11 · P-07 · HU-03-C4 | el fichero de datos contiene a Ana y a Luis, los dos con `id=1` | se llama a `storage.cargar()` | lanza `ValueError` con el mensaje de CA-31 |
| CA-37 | RN-07, RN-09 · P-08 · HU-03-C1 | el fichero de datos contiene a Ana con `email="Ana@EMPRESA.com"` | arranco la API y pido `GET /empleados/1` | recibo 200 con `email="Ana@EMPRESA.com"` |
| CA-38 | RN-07, RN-09 · P-08 · HU-03-C1 | el fichero de datos contiene a Ana con `nombre=" Ana López "` | arranco la API y pido `GET /empleados/1` | recibo 200 con `nombre=" Ana López "` |
| CA-40 | RN-11 · P-07 · HU-03-C4 | el fichero de datos existe y tiene 0 bytes | se llama a `storage.cargar()` | lanza `ValueError` con el mensaje de CA-31 y el fichero sigue teniendo 0 bytes |
| CA-41 | RN-07, RN-11 · P-07, P-08 · HU-03-C4 | el fichero de datos contiene a Ana con `nombre="   "` | se llama a `storage.cargar()` | lanza `ValueError` con el mensaje de CA-31 |
| CA-48 | RN-13 · HU-03-C2 | la API ha arrancado con Ana, Luis y Marta guardados | envío el alta de Eva y el guardado falla | el contenido del fichero de datos es idéntico al de antes |
| CA-50 | RN-10, RN-13 · HU-03-C3 | el fichero de datos no existe y la API ha arrancado | envío el alta de Ana y el guardado falla | el fichero de datos sigue sin existir |

## 8. Requisitos no funcionales

- Plataforma: Python 3.13 o 3.14 con FastAPI.
- Persistencia: fichero JSON `db/empleados.json`, con el formato de RN-07.
- Autenticación: N/A.

- Interfaz para pruebas (módulo `app/storage.py`):
  - `storage.RUTA_DB`: ruta del fichero de datos, `db/empleados.json`.
  - `storage.reset()`: reinicia el estado entre tests.
  - `storage.cargar()`: carga inicial de los datos desde `storage.RUTA_DB`.
  - `storage.RUTA_DB` se consulta en cada carga y en cada guardado, así que un test PUEDE cambiarla por
    la ruta de un fichero temporal.
  - `storage.reset()` deja el directorio vacío en memoria. No lee, escribe ni borra el fichero de datos.
  - `storage.cargar()` sustituye el directorio en memoria por el contenido del fichero (RN-09 a RN-11);
    no añade a lo que ya hubiera.
  - La carga se hace al arrancar la aplicación, no al importar sus módulos. En un test, arrancar es
    entrar en `with TestClient(app)`, y parar y volver a arrancar es salir, llamar a `storage.reset()`
    y entrar de nuevo.

## 9. Preguntas abiertas

Las marcadas las decidió el humano el 2026-12-27: la suposición queda aprobada como está escrita, salvo
en P-02, P-03, P-12 a P-14, P-16, P-18 a P-22 y P-26, que llevan su decisión. No queda ninguna pendiente.

Lo que P-01, P-02, P-03, P-09 y P-14 a P-20 dicen del alta vale también para la actualización, y lo que P-05,
P-12 y P-21 dicen del `id` de la consulta, también para el de la actualización y el de la baja (sprint 3).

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
  *Ampliada a la actualización por decisión del humano, HU-06-C11 (sprint 3).*
- [x] **P-05 (id no entero al consultar):** ¿qué se responde a `GET /empleados/abc`? Suposición: 422 con
  el formato estándar de FastAPI. Un entero que no existe, incluidos el 0 y los negativos, da 404.
  *Precisada por P-21 (sprint 1).*
- [x] **P-06 (creación del fichero):** si el fichero no existe, ¿cuándo se crea? Suposición: en la
  primera alta aceptada, no al arrancar. La carpeta que lo contiene DEBE existir.
- [x] **P-07 (fichero dañado):** ¿qué se considera dañado y cómo se avisa? Suposición: lo es si no es un
  JSON válido (también si está vacío, con 0 bytes), si no cumple RN-07 o si repite un `id`. No se
  comprueba si hay emails repetidos. El aviso es un `ValueError` con el mensaje
  `Fichero de datos dañado: <ruta>`, que detiene el arranque. *Precisada por P-18 y P-19 (sprint 1).*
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
  propio. Depende de ella CA-49, que solo comprueba el código. *Precisada por P-22 (sprint 1).*
- [x] **P-12 (formas del id al consultar):** ¿qué se hace con un `id` escrito como `01`, `+1` o `1.0`?
  Decisión: se interpreta como el entero 1 y se devuelve ese empleado; `abc`, `1.5` o `true` dan 422.
  Completa P-05. Sin CA propio.
- [x] **P-13 (campos desconocidos en el fichero):** ¿está dañado un fichero con campos desconocidos?
  Decisión: no; cumple el formato y se carga. Esos campos no se conservan: se pierden en el siguiente
  guardado. Si contienen texto no codificable, el fichero sí está dañado, como con ese texto en cualquier
  otra parte (RN-07). Sin CA propio. *Precisada por P-18 y P-19 (sprint 1).*
- [x] **P-14 (emails del fichero al buscar repetidos):** ¿qué texto del fichero se compara? Decisión: el
  guardado, tal cual, sin distinguir mayúsculas y minúsculas y sin extraer el email que devolvería
  `EmailStr`. `Ana <ana@empresa.com>` en el fichero no cuenta como repetido de `ana@empresa.com`. Sin CA
  propio.
- [x] **P-15 (cuerpo del 422 que no se puede enviar):** sustituye a P-10, que solo trataba el texto no
  codificable. Los números no finitos y los bytes que no son UTF-8 tampoco se pueden enviar en `input`.
  ¿Qué cuerpo se devuelve? Suposición: la forma reducida de P-10 (`detail` con solo `loc`, `msg` y `type`
  en todos sus elementos) siempre que el cuerpo estándar no se pueda enviar, y solo entonces, también si el
  dato procede de un campo ignorado y el alta se rechaza por otro motivo. Lo que P-10 decidía para el texto
  no codificable no cambia. Dependen de P-15 CA-45, CA-46, CA-52 a CA-56, CA-58 y CA-60.
- [x] **P-16 (cuerpo que no es UTF-8 con `Content-Type` JSON):** ¿se rechaza siempre y con el mismo código?
  Decisión: no, se deja lo que hace FastAPI. Si no puede decodificar el cuerpo
  (`{"nombre":"\xff"}`), 400 con `There was an error parsing the body`, en inglés. Si lo decodifica pero no
  es JSON (`\xff\xfe`), el 422 estándar. Si lo decodifica y es JSON, se valida como cualquier otra alta: una
  correcta en UTF-16 o UTF-32 se acepta con 201, y los bytes `\xed\xa0\x80` en el `nombre`, que se leen como
  un sustituto suelto, dan 422 por RN-12. Completa P-01. Depende de ella CA-59. *Precisada por P-18 (sprint 1).*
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
  P-21 y P-22 (sprint 1).*
- [x] **P-19 (números no finitos en el fichero):** ¿está dañado un fichero con `NaN` o `Infinity` en un campo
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
- [x] **P-22 (id siguiente que no se puede escribir):** si el fichero se editó a mano y su mayor `id` está en
  el límite, el siguiente no se puede escribir. ¿Qué responde un alta válida? Decisión: 500, como cualquier
  fallo al guardar (P-11), con las garantías de RN-13: el fichero queda intacto, sin temporal, y el alta no
  se registra. La API arranca y consulta a los empleados del fichero con normalidad. Hoy pasa con un `id` de
  4300 cifras, todas 9, porque el siguiente tendría 4301; es un ejemplo, no contrato. Solo con altas de la
  API no se llega a ese `id`. Es la única excepción al 500 de RN-15. Precisa P-11 y P-18. Sin CA propio, por
  el mismo motivo que P-21: se comprueba en el paso 7.
- [x] **P-23 (filtro vacío):** ¿qué se responde a `GET /empleados?cargo=` o `?activo=`? Suposición: se rechaza
  con el 422 estándar de FastAPI, como cualquier otro valor no válido (HU-05-C4 y HU-05-C6). Para no filtrar,
  no se envía el parámetro. Depende de ella CA-74.
- [x] **P-24 (filtro repetido):** ¿qué se hace con `GET /empleados?cargo=analista&cargo=soporte`? Suposición:
  se usa solo el último valor (`soporte`) y los anteriores se ignoran, aunque no sean válidos, que es lo que
  hace FastAPI. No se pueden pedir varios cargos a la vez. Depende de ella CA-76 (sprint 3).
- [x] **P-25 (valores de `activo` en la consulta):** ¿qué valores se admiten además de `true` y `false`?
  Suposición: los que Pydantic convierte en booleano, sin distinguir mayúsculas y minúsculas: `true`, `1`,
  `t`, `yes`, `y` y `on` para los activos, y `false`, `0`, `f`, `no`, `n` y `off` para los de baja. Cualquier
  otro, como `quizás` o `sí`, da 422; el rechazo de `quizás` lo fija HU-05-C6. Depende de ella CA-77, que
  comprueba `1` y `0` (sprint 3). Solo vale para la consulta: en el cuerpo de la actualización se aplica
  P-29.
- [x] **P-26 (parámetros desconocidos en la consulta):** ¿qué se hace en `GET /empleados` con un parámetro
  distinto de `cargo` y `activo`, por ejemplo `?puesto=analista`? Decisión: se rechaza la consulta entera con
  el 422 estándar de FastAPI (P-01), con `loc` `["query", "<parámetro>"]`, aunque los filtros sean correctos.
  También es desconocido un nombre mal escrito o con mayúsculas, como `carg` o `Cargo`. Solo afecta a
  `GET /empleados`: P-04 no cambia, así que los campos desconocidos del alta se siguen ignorando, y la
  consulta por id sigue igual. Depende de ella CA-75.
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
