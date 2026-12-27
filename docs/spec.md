# SPEC — Directorio de empleados

**Versión:** 1.2
**Estado:** Aprobada (2026-12-27)
**Última actualización:** 2026-12-27

## 1. Objetivo

API REST para que el responsable de personal administre el directorio de empleados de la empresa.
Permite dar de alta empleados, consultarlos por su id y recuperarlos al volver a arrancar la API,
porque los datos se guardan en un fichero JSON.

## 2. Alcance

### Incluido

- Alta de un empleado, con validación de sus datos (HU-01).
- Consulta de un empleado por su id (HU-02).
- Guardado en `db/empleados.json` tras cada alta y carga al arrancar (HU-01, HU-03).

### Fuera de alcance

El resto del enunciado está en `docs/backlog.md` y se especificará en su sprint:

- Listar y filtrar empleados (HU-04, HU-05).
- Actualizar y dar de baja empleados (HU-06, HU-07).
- Contratos (HU-08, HU-09, HU-10).

## 3. Glosario

| Término | Definición |
|---------|------------|
| Empleado | Persona registrada en el directorio, con los campos de la sección 4 |
| Directorio | Conjunto de todos los empleados registrados, activos y de baja |
| Alta | Registro de un empleado nuevo |
| Activo | Empleado con `activo=true` |
| De baja | Empleado con `activo=false`; sigue en el directorio |
| Cargo | Puesto del empleado: `desarrollador`, `analista`, `manager` o `soporte` |
| Carácter de espaciado | Todo carácter para el que `str.isspace()` de Python es verdadero: espacio, tabulador, salto de línea, retorno de carro, espacio de no separación (U+00A0) y los demás que cumplen esa condición |
| Fichero de datos | Fichero JSON indicado por `storage.RUTA_DB` |
| Arrancar | Inicio de la aplicación, antes de atender peticiones |

## 4. Modelo de datos

### Empleado

| Campo | Tipo | Obligatorio | Por defecto | Restricciones | Descripción |
|-------|------|-------------|-------------|---------------|-------------|
| `id` | int | Sí (generado) | — | > 0, único (RN-01) | Identificador |
| `nombre` | str | Sí | — | Al menos un carácter que no sea de espaciado; en el alta se recorta (RN-04) | Nombre |
| `email` | str | Sí | — | Email válido, único; en el alta se pasa a minúsculas (RN-02) | Correo electrónico |
| `cargo` | enum (str) | Sí | — | Exactamente `desarrollador`, `analista`, `manager` o `soporte` | Puesto |
| `activo` | bool | Sí (generado) | `true` en el alta (RN-03) | — | Si está activo o de baja |

Un email es válido si lo acepta `EmailStr` de Pydantic, sin más reglas. En el alta se guarda el email que
devuelve `EmailStr`, pasado entero a minúsculas (RN-02, P-09). Al cargar el fichero, `EmailStr` solo decide
si el email es válido: se conserva el texto del fichero, no el que devuelve `EmailStr` (RN-09).

### Esquemas de la API

| Esquema | Uso | Campos |
|---------|-----|--------|
| `EmpleadoCrear` | Entrada en `POST /empleados` | `nombre`, `email`, `cargo` (todos obligatorios) |
| `Empleado` | Salida | `id`, `nombre`, `email`, `cargo`, `activo` |

## 5. Contrato de la API

### 5.1 `POST /empleados` — Dar de alta a un empleado

- **Entrada:** `EmpleadoCrear`. Los demás campos se ignoran (RN-05).
- **Respuesta OK:** `201 Created` → `Empleado`, con el `email` en minúsculas (RN-02) y el `nombre` sin
  espaciado al principio ni al final (RN-04), tal como se guardan.
- **Errores** (P-01); si se dan los dos, se responde 422:

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 422 | Falta un campo obligatorio o su valor no cumple la sección 4 | Formato estándar de FastAPI |
  | 409 | Ya hay un empleado con ese email (RN-02) | `{"detail": "Ya existe un empleado con ese email"}` |

### 5.2 `GET /empleados/{id}` — Consultar un empleado

- **Entrada:** `id` (int) en la ruta.
- **Respuesta OK:** `200 OK` → `Empleado`, esté activo o de baja.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 404 | No hay ningún empleado con ese `id` | `{"detail": "Empleado no encontrado"}` (P-01) |
  | 422 | El `id` no es un número entero (P-05) | Formato estándar de FastAPI |

## 6. Reglas de negocio

- **RN-01 (id):** el sistema asigna como `id` el mayor `id` del directorio más 1, contando a los
  empleados de baja, o 1 si el directorio está vacío. Un `id` nunca se reutiliza.
- **RN-02 (email único):** no puede haber dos empleados con el mismo email, sin distinguir mayúsculas
  y minúsculas, aunque uno esté de baja. En el alta, el email se pasa entero a minúsculas, y así se
  guarda y se devuelve (P-02).
- **RN-03 (activo en el alta):** todo empleado queda con `activo=true` al darlo de alta.
- **RN-04 (nombre):** en el alta se quitan todos los caracteres de espaciado del principio y del final
  del nombre, y así se guarda y se devuelve; los interiores no cambian (P-03). El nombre DEBE tener al
  menos un carácter que no sea de espaciado: si al quitarlos queda vacío, el alta se rechaza.
- **RN-05 (datos ignorados):** si el alta incluye `id` o `activo`, se ignoran, tengan el valor que
  tengan, y el alta no se rechaza. Cualquier otro campo desconocido también se ignora (P-04).
- **RN-06 (alta rechazada):** un alta rechazada no guarda nada: `GET /empleados/{id}` con el `id` que
  le habría tocado devuelve 404 con `{"detail": "Empleado no encontrado"}` y el fichero de datos queda
  como estaba.
- **RN-07 (formato del fichero de datos):** JSON en UTF-8 con un objeto que tiene dos listas,
  `empleados` y `contratos`. Cada elemento de `empleados` tiene los cinco campos de `Empleado`, todos
  obligatorios y con las restricciones de la sección 4, salvo la unicidad del `email`: no se comprueba al
  cargar, y un fichero con emails repetidos cumple el formato (P-07). Un `email` con mayúsculas o un
  `nombre` con espaciado al principio o al final también cumplen el formato (P-08). En esta versión
  `contratos` está vacía y se mantiene en el fichero al guardar.
- **RN-08 (guardado):** cada alta aceptada se guarda en el fichero de datos antes de responder.
- **RN-09 (carga):** al arrancar, el directorio pasa a contener exactamente los empleados del fichero
  de datos, con los mismos valores: ni el `email` se pasa a minúsculas ni el `nombre` se recorta (P-08).
- **RN-10 (fichero inexistente):** si el fichero de datos no existe, la API arranca con el directorio
  vacío. El fichero se crea en la primera alta aceptada (P-06).
- **RN-11 (fichero dañado):** si el fichero de datos no es un JSON válido o no cumple RN-07, incluidos
  dos empleados con el mismo `id`, la API no arranca, avisa con un error que indica la ruta del
  fichero y no lo modifica (P-07).

## 7. Criterios de aceptación

Datos de ejemplo que usan los criterios:

| Nombre corto | Empleado guardado |
|--------------|-------------------|
| Ana | `{"id": 1, "nombre": "Ana López", "email": "ana@empresa.com", "cargo": "desarrollador", "activo": true}` |
| Luis | `{"id": 2, "nombre": "Luis Pérez", "email": "luis@empresa.com", "cargo": "analista", "activo": true}` |
| Marta | `{"id": 3, "nombre": "Marta Ruiz", "email": "marta@empresa.com", "cargo": "soporte", "activo": false}` |
| Eva | `{"nombre": "Eva Gil", "email": "eva@empresa.com", "cargo": "manager"}` (solo como alta) |

- "El alta de Ana" (o de Luis) es un `POST /empleados` con su `nombre`, `email` y `cargo`.
- "No se guarda nada" se comprueba como indica RN-06.
- Si no se dice otra cosa, el directorio empieza vacío.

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

### Consulta de un empleado

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-20 | `GET /empleados/{id}` · HU-02-C1 | he dado de alta a Ana y a Luis | pido `GET /empleados/2` | recibo 200 y el cuerpo es exactamente el de Luis |
| CA-21 | `GET /empleados/{id}` · HU-02-C1 | la API ha arrancado con Ana, Luis y Marta guardados | pido `GET /empleados/3` | recibo 200 y el cuerpo es exactamente el de Marta, con `activo=false` |
| CA-22 | `GET /empleados/{id}` · P-01 · HU-02-C2 | el directorio está vacío | pido `GET /empleados/1` | recibo 404 con `{"detail": "Empleado no encontrado"}` |
| CA-23 | `GET /empleados/{id}` · P-05 · HU-02-C2 | el directorio está vacío | pido `GET /empleados/abc` | recibo 422 |
| CA-39 | `GET /empleados/{id}` · P-01, P-05 · HU-02-C2 | el directorio está vacío | pido `GET /empleados/0` y `GET /empleados/-1` (un caso por id) | recibo 404 con `{"detail": "Empleado no encontrado"}` |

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
en P-02 y P-03, que llevan su decisión. Las que están sin marcar llevan la opción más simple como
suposición, pendiente de que el humano la apruebe.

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
  cualquier otro campo desconocido del alta también se ignora sin error.
- [x] **P-05 (id no entero al consultar):** ¿qué se responde a `GET /empleados/abc`? Suposición: 422 con
  el formato estándar de FastAPI. Un entero que no existe, incluidos el 0 y los negativos, da 404.
- [x] **P-06 (creación del fichero):** si el fichero no existe, ¿cuándo se crea? Suposición: en la
  primera alta aceptada, no al arrancar. La carpeta que lo contiene DEBE existir.
- [x] **P-07 (fichero dañado):** ¿qué se considera dañado y cómo se avisa? Suposición: lo es si no es un
  JSON válido (también si está vacío, con 0 bytes), si no cumple RN-07 o si repite un `id`. No se
  comprueba si hay emails repetidos. El aviso es un `ValueError` con el mensaje
  `Fichero de datos dañado: <ruta>`, que detiene el arranque.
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

## 10. Historial de cambios

| Versión | Fecha | Cambio | CA afectados |
|---------|-------|--------|--------------|
| 1.0 | 2026-12-27 | Sprint 01: alta de empleados (HU-01), consulta por id (HU-02) y recuperación de los datos al arrancar (HU-03) | Nuevos: CA-01…CA-19 (HU-01), CA-20…CA-23 (HU-02), CA-24…CA-34 (HU-03). Modificados: ninguno. Eliminados: ninguno |
| 1.1 | 2026-12-27 | Sprint 01 (HU-01, HU-03): el humano decide P-01 a P-07. Cambian P-02 (email entero en minúsculas) y P-03 (nombre sin espaciado al principio ni al final), y con ellas RN-02, RN-04, RN-07 y RN-09. Se abre P-08 | Nuevos: CA-35 y CA-36 (HU-01), CA-37 y CA-38 (HU-03). Modificados respecto a la 1.0: CA-18 y CA-19 (HU-01), que siguen siendo Nuevos en el sprint. Eliminados: ninguno |
| 1.2 | 2026-12-27 | Sprint 01 (HU-01, HU-02, HU-03): correcciones de la revisión del plan. RN-07 exceptúa la unicidad del email, la sección 4 define email válido y P-03 define el espaciado. El humano aprueba P-08. Se abre P-09 | Nuevos: CA-39 (HU-02), CA-40 y CA-41 (HU-03). Modificados respecto a la 1.1: CA-30 (HU-03), que sigue siendo Nuevo en el sprint. Eliminados: ninguno |
