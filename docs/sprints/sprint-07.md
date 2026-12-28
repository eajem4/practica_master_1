# Sprint 07

**Estado:** Cerrado
**Inicio:** 2026-12-28
**Cierre:** 2026-12-28

El humano aprobó el objetivo y la historia el 2026-12-28, y decidió que es el `último sprint`.

## Objetivo

El responsable de la API podrá guardar los empleados y los contratos en un servidor PostgreSQL, configurado fuera del código, y
la API seguirá respondiendo igual que hasta ahora.

## Historias

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-18 | Guardar los datos en PostgreSQL | M | Terminada |

El detalle y los criterios están en `docs/backlog.md`.

**No es un sprint del enunciado:** es una idea del humano, descrita en `docs/criterios-postgresql.md`. Se aparta del
`empleados.json` que pide el enunciado; la decisión está recogida en `AGENTS.md`.

**Aviso sobre la rúbrica (criterio 5):** pide que todas las pruebas pasen al ejecutar `pytest`. Desde este sprint, para
ejecutarlas hace falta un PostgreSQL en marcha con la base de datos de los tests.

## Avisos para el arquitecto

- **Reglas que cambian:** están en "Choca con" de HU-18. Las antiguas no se borran: se marcan como sustituidas.
- **Las respuestas no cambian (C2),** salvo el rechazo de un nombre con el carácter nulo (C10).
- **Entorno:** el proyecto no usa Docker ni `scripts/`. El servidor PostgreSQL y las bases de datos los prepara el humano por su
  cuenta, así que no hay tareas para ello.
- **Sin migración:** no hay datos antiguos. El directorio empieza vacío.
- **Decidido por el humano (2026-12-28), tablas bloqueadas al arrancar:** se mantiene lo de hoy. La API espera unos 5 segundos y,
  si siguen bloqueadas, no arranca. El detalle está en HU-18-C14.

## Regresión en este sprint

Vale la excepción del sprint 07 de `AGENTS.md`: hasta que termine el paso 5, los tests anteriores pueden estar en rojo, también
por un error. Al terminar el paso 5, toda la suite tiene que estar en verde.

## Fuera del sprint

- Importar los datos de un `db/empleados.db` o un `empleados.json` anterior.
- Crear el servidor o las bases de datos desde el proyecto, con Docker, con scripts o desde la API.
- Usuarios y permisos en la API, pool de conexiones, varios procesos, migraciones con Alembic, copias de seguridad y despliegue
  en un servidor.
- Otros cambios en las respuestas de la API, o consultas y filtros nuevos.

## Tareas

Las tareas son de HU-18. Las reglas nuevas son RN-41 a RN-48 de la spec. `requirements.txt` ya incluye `psycopg[binary]` y
`python-dotenv`. S7-T01 a S7-T05 las hace el `desarrollador`; S7-T06, el `tester` en el paso 4.

### S7-T01 — Leer la configuración y conectar

- **Qué:** sustituir `storage.RUTA_DB` por `storage.URL_DB`, leída de `DATABASE_URL`, y abrir una conexión de PostgreSQL por
  operación, con sus esperas. Al arrancar, avisar si falta la variable o no se puede conectar, sin mostrar la contraseña.
- **Ficheros:** modifica `app/storage.py` y `app/main.py`
- **Criterios:** CA-316 a CA-322
- **Hecho cuando:** importar `app.main` no conecta con PostgreSQL ni falla sin `DATABASE_URL`. Los tests de esos CA pasan al
  terminar S7-T02: la preparación de cada test llama a `storage.crear_tablas()`.

### S7-T02 — Crear las tablas

- **Qué:** crear las dos tablas con los tipos de la sección 4, las dos o ninguna, y usarlo al arrancar solo si no hay ninguna.
- **Ficheros:** modifica `app/storage.py` y `app/main.py`
- **Criterios:** CA-281, CA-284, CA-324, CA-325
- **Hecho cuando:** pasan los tests de esos CA y los de S7-T01.

### S7-T03 — Leer los datos y comprobarlos al arrancar

- **Qué:** responder a las consultas leyendo de PostgreSQL y no arrancar si los datos no son válidos, falta una tabla o una
  columna, o no se pueden leer.
- **Ficheros:** modifica `app/storage.py` y `app/main.py`; `app/models.py`, si hace falta
- **Criterios:** CA-28, CA-30, CA-33, CA-34, CA-37, CA-38, CA-41, CA-137 a CA-139, CA-141, CA-146, CA-206, CA-220, CA-222,
  CA-224, CA-282, CA-283, CA-286, CA-314, CA-323, CA-334. Eliminados: CA-32, CA-40, CA-285, CA-287, CA-288, CA-315
- **Hecho cuando:** pasan los tests de esos CA y los de S7-T01 y S7-T02.

### S7-T04 — Guardar los cambios

- **Qué:** guardar en PostgreSQL cada alta, actualización, baja, registro, corrección y anulación, entera o nada; rechazar un
  nombre con el carácter nulo, y quitar lo que quede de SQLite en el código, los comentarios y las docstrings.
- **Ficheros:** modifica `app/storage.py` y `app/models.py`
- **Criterios:** CA-10, CA-11, CA-29, CA-48, CA-49, CA-79, CA-95, CA-98, CA-102, CA-107, CA-131, CA-133 a CA-135, CA-175,
  CA-190, CA-193, CA-199, CA-204, CA-207, CA-208, CA-223, CA-290, CA-291, CA-305, CA-328 a CA-331. Eliminado: CA-289
- **Hecho cuando:** pasan los tests de esos CA, los de S7-T03 y todos los de los sprints 1 a 5.

### S7-T05 — Fallos de PostgreSQL con la API en marcha

- **Qué:** responder 500, sin modificar nada, a la petición que no puede leer o guardar los datos que necesita, o que los encuentra
  no válidos, y seguir trabajando sin reiniciar cuando PostgreSQL vuelve o termina el bloqueo.
- **Ficheros:** modifica `app/storage.py`; los de `app/routers/`, si hace falta
- **Criterios:** CA-292, CA-294, CA-295, CA-297, CA-299 a CA-301, CA-306 a CA-313, CA-326, CA-327. Eliminados: CA-293, CA-296,
  CA-298
- **Hecho cuando:** pasan los tests de esos CA, la suite completa está en verde y `mypy app` no da errores.

### S7-T06 — Proteger la base de datos en los tests

- **Qué:** hacer que la suite use solo `TEST_DATABASE_URL` y se pare antes de conectarse si no es segura (RN-48). La hace el
  `tester` en el paso 4, porque no toca `app/`.
- **Ficheros:** ninguno de `app/`; modifica `tests/conftest.py`
- **Criterios:** CA-332, CA-333, CA-335
- **Hecho cuando:** pasan los tests de esos CA. CA-332 ya debe estar en verde en la fase roja; CA-333 y CA-335 necesitan
  `storage.URL_DB` (S7-T01) y `storage.crear_tablas()` (S7-T02).

### Avisos para el desarrollador

- **Contraseña (CA-322):** con una dirección mal escrita, el error de `psycopg` puede repetir un trozo con la contraseña. Con
  `raise ... from error`, ese texto sale en la traza: hay que usar `from None`.
- **Espera para conectar (CA-320, CA-321):** `connect_timeout` cuenta por cada dirección a la que se intenta conectar, y
  `localhost` puede ser dos (`::1` y `127.0.0.1`), igual que una dirección con dos servidores: serían 10 segundos. El límite es para el conjunto. Tiene que mandar sobre el
  `connect_timeout` que lleve la dirección.
- **Espera ante un bloqueo (CA-326):** `lock_timeout` se fija después de conectar. Si se pasa en el parámetro `options` de
  `connect`, borra las opciones de la dirección (P-61, CA-284, CA-300). Tiene que mandar sobre el `lock_timeout` que lleve la
  dirección.
- **`.env` (CA-316 a CA-319):** se lee el de la carpeta de trabajo, `load_dotenv(".env")`. Sin argumentos, `load_dotenv` busca a
  partir de la carpeta de `app/`.
- **Clasificar los errores al arrancar:** una columna que falta y una fecha `infinity` son un daño, pero `psycopg` las comunica
  como `UndefinedColumn` y `DataError`, que son `psycopg.Error`, igual que un bloqueo (`LockNotAvailable`), que no lo es.
- **Saber qué tablas hay (CA-286, CA-314):** hay que mirarlo sin leer las tablas, para que un bloqueo dé el aviso de "No se puede
  leer" y no parezca que faltan.
- **Leer antes de escribir (CA-311, CA-312):** el 404 y el 409 se deciden con un `SELECT` normal. `SELECT ... FOR UPDATE` esperaría
  al bloqueo de escritura.
- **Ids (CA-302, CA-303, CA-305):** un id que no cabe en `BIGINT` es un 404 al buscarlo y un 500 al guardar el siguiente. El id lo
  calcula la API, sin secuencias.
- **Textos:** los emails y los nombres se comparan en Python, como hasta ahora (P-20, RN-33).

### Fase roja

Para el `tester`:

- **Excepción del sprint 07:** se adaptan `tests/conftest.py`, `tests/utilidades.py` y las líneas que leen o escriben el fichero de
  SQLite, sin cambiar lo que cada test comprueba de la API. `tests/api_interrumpida.py` deja de hacer falta: CA-288 y CA-289 se
  eliminan. Los CA que cambian solo en la referencia no cambian lo que comprueban.
- **Preparar cada test:** se borran las dos tablas, el tipo `contratos` de CA-284 y las funciones de los *triggers*, y se crean
  otra vez las tablas. Se hace al empezar, no al terminar, para que un test interrumpido no estropee el siguiente.
- **Seguridad (S7-T06):** la comprobación va antes que cualquier conexión, al cargar `conftest.py`. CA-332 usa direcciones
  inventadas: no se conecta a ningún sitio. El nombre de la base de datos se comprueba otra vez al conectar, antes de borrar.
- **`DATABASE_URL`:** al importar `app`, `storage.URL_DB` apunta a la base de datos de verdad. Hay que cambiarla antes de cualquier
  arranque. En los CA "en otro proceso", el proceso no debe heredar `DATABASE_URL` ni usar el `.env` del proyecto. En CA-318 y
  CA-319 hay que comprobar, antes de arrancar, que `storage.URL_DB` no tiene ninguna dirección, sin mostrar su valor si falla: si
  el código leyera por error el `.env` del proyecto, el arranque usaría la base de datos de verdad.
- **Suite sin una variable (CA-332, CA-335):** el `.env` del proyecto las define; por eso se ejecuta desde una carpeta temporal,
  con la del proyecto en `PYTHONPATH`, y el proceso no debe heredar la que falta. En CA-335 usa la misma base de datos de los
  tests: antes de lanzarlo hay que cerrar las conexiones propias.
- **Contraseña incorrecta (CA-320, CA-322):** un servidor configurado para no pedir contraseña (`trust`) la acepta. El test lo
  comprueba antes con una conexión propia y, si pasa, omite ese caso y lo dice.
- **Cortar la conexión (CA-328):** después de `pg_terminate_backend`, el *trigger* necesita una espera corta (`pg_sleep`), para que
  el corte llegue antes de terminar el guardado.
- **Bloqueos:** cada caso puede tardar unos 5 segundos. Si la conexión del test que lee el contenido deja una transacción abierta,
  bloquea el borrado de las tablas del test siguiente: hay que cerrarla siempre.
- **Solo la tabla `empleados` (CA-325):** tiene que ser la que crea `storage.crear_tablas()`; por ejemplo, se crean las dos y se
  borra `contratos`. Con una tabla sin clave primaria, PostgreSQL rechaza la clave ajena de `contratos`.
- **Datos que las tablas no admiten:** se usan las "tablas sin restricciones" de la sección 7 de la spec.

### Cobertura

Donde pone "solo la referencia", el CA cita ahora la regla nueva y su comportamiento no cambia.

| CA | Cambio | Historia | Tarea |
|----|--------|----------|-------|
| CA-10 | Modificado (solo la referencia) | HU-01-C6, HU-17-C3, HU-18-C3 | S7-T04 |
| CA-11 | Modificado (solo la referencia) | HU-01-C6 | S7-T04 |
| CA-28 | Modificado | HU-03-C3, HU-18-C7 | S7-T03 |
| CA-29 | Modificado | HU-03-C3, HU-18-C7 | S7-T04 |
| CA-30 | Modificado | HU-03-C4, HU-17-C7, HU-17-C19, HU-18-C13, HU-18-C15 | S7-T03 |
| CA-32 | Eliminado | HU-03-C4, HU-17-C7 | S7-T03 |
| CA-33 | Modificado | HU-03-C4, HU-17-C9, HU-18-C13 | S7-T03 |
| CA-34 | Modificado (solo la referencia) | HU-03-C4, HU-17-C9 | S7-T03 |
| CA-37 | Modificado (solo la referencia) | HU-03-C1 | S7-T03 |
| CA-38 | Modificado (solo la referencia) | HU-03-C1 | S7-T03 |
| CA-40 | Eliminado | HU-03-C4, HU-17-C9 | S7-T03 |
| CA-41 | Modificado (solo la referencia) | HU-03-C4, HU-17-C9 | S7-T03 |
| CA-48 | Modificado (solo la referencia) | HU-03-C2, HU-17-C4 | S7-T04 |
| CA-49 | Modificado (solo la referencia) | HU-01-C6, HU-17-C5, HU-18-C2, HU-18-C9 | S7-T04 |
| CA-79 | Modificado (solo la referencia) | HU-06-C4 | S7-T04 |
| CA-95 | Modificado (solo la referencia) | HU-06-C4, HU-17-C4 | S7-T04 |
| CA-98 | Modificado (solo la referencia) | HU-07-C3 | S7-T04 |
| CA-102 | Modificado (solo la referencia) | HU-07-C3, HU-17-C4 | S7-T04 |
| CA-107 | Modificado (solo la referencia) | HU-08-C7 | S7-T04 |
| CA-131 | Modificado (solo la referencia) | HU-08-C7, HU-17-C4, HU-17-C5 | S7-T04 |
| CA-133 | Modificado (solo la referencia) | HU-08-C7 | S7-T04 |
| CA-134 | Modificado (solo la referencia) | HU-08-C7 | S7-T04 |
| CA-135 | Modificado (solo la referencia) | HU-08-C7, HU-08-C31 | S7-T04 |
| CA-137 | Modificado (solo la referencia) | HU-08-C4, HU-08-C30, HU-17-C9 | S7-T03 |
| CA-138 | Modificado (solo la referencia) | HU-08-C9, HU-08-C30, HU-17-C9 | S7-T03 |
| CA-139 | Modificado | HU-08-C6, HU-08-C10, HU-08-C12, HU-08-C14, HU-08-C30, HU-17-C9, HU-18-C13 | S7-T03 |
| CA-141 | Modificado (solo la referencia) | HU-09-C2 | S7-T03 |
| CA-146 | Modificado (solo la referencia) | HU-08-C31, HU-09-C1 | S7-T03 |
| CA-175 | Modificado (solo la referencia) | HU-12-C1, HU-12-C6 | S7-T04 |
| CA-190 | Modificado (solo la referencia) | HU-12-C6, HU-12-C14, HU-17-C4 | S7-T04 |
| CA-193 | Modificado (solo la referencia) | HU-13-C1, HU-13-C14 | S7-T04 |
| CA-199 | Modificado (solo la referencia) | HU-13-C3, HU-13-C27, HU-17-C4 | S7-T04 |
| CA-204 | Modificado (solo la redacción) | HU-13-C14, HU-13-C19, HU-13-C29 | S7-T04 |
| CA-206 | Modificado (solo la referencia) | HU-13-C9 | S7-T03 |
| CA-207 | Modificado (solo la referencia) | HU-13-C1, HU-13-C3, HU-13-C26 | S7-T04 |
| CA-208 | Modificado (solo la referencia) | HU-13-C1, HU-13-C3, HU-13-C26 | S7-T04 |
| CA-220 | Modificado | HU-13-C11, HU-13-C25, HU-18-C13 | S7-T03 |
| CA-222 | Modificado (solo la referencia) | HU-13-C23 | S7-T03 |
| CA-223 | Modificado (solo la referencia) | HU-13-C14, HU-13-C23 | S7-T04 |
| CA-224 | Modificado (solo la referencia) | HU-08-C30, HU-13-C1 | S7-T03 |
| CA-281 | Modificado | HU-18-C7 | S7-T02 |
| CA-282 | Modificado (solo la referencia) | HU-17-C10, HU-18-C7, HU-18-C15 | S7-T03 |
| CA-283 | Modificado (solo la referencia) | HU-17-C11 | S7-T03 |
| CA-284 | Modificado | HU-17-C15, HU-17-C19, HU-18-C7, HU-18-C15 | S7-T02 |
| CA-285 | Eliminado | HU-17-C15 | S7-T03 |
| CA-286 | Modificado | HU-17-C16, HU-17-C19, HU-17-C20, HU-18-C14, HU-18-C15 | S7-T03 |
| CA-287 | Eliminado | HU-17-C16 | S7-T03 |
| CA-288 | Eliminado | HU-17-C6, HU-17-C8 | S7-T03 |
| CA-289 | Eliminado | HU-17-C6 | S7-T04 |
| CA-290 | Modificado | HU-18-C1 | S7-T04 |
| CA-291 | Modificado | HU-17-C4, HU-18-C9 | S7-T04 |
| CA-292 | Modificado | HU-17-C12, HU-17-C13, HU-18-C9 | S7-T05 |
| CA-293 | Eliminado | HU-17-C12, HU-17-C13 | S7-T05 |
| CA-294 | Modificado (solo la referencia) | HU-17-C12, HU-17-C13, HU-17-C17 | S7-T05 |
| CA-295 | Modificado (solo la referencia) | HU-17-C12, HU-17-C13, HU-17-C20, HU-18-C11 | S7-T05 |
| CA-296 | Eliminado | HU-17-C12, HU-17-C13 | S7-T05 |
| CA-297 | Modificado (solo la referencia) | HU-17-C14 | S7-T05 |
| CA-298 | Eliminado | HU-17-C14 | S7-T05 |
| CA-299 | Modificado (solo la referencia) | HU-17-C2, HU-17-C4, HU-17-C18, HU-17-C20, HU-18-C14 | S7-T05 |
| CA-300 | Modificado | HU-17-C2, HU-17-C4, HU-17-C18, HU-18-C2, HU-18-C4 | S7-T05 |
| CA-301 | Modificado | HU-17-C2, HU-17-C12, HU-18-C2 | S7-T05 |
| CA-305 | Modificado (solo la referencia) | HU-17-C4 | S7-T04 |
| CA-306 | Modificado (solo la referencia) | HU-17-C17 | S7-T05 |
| CA-307 | Modificado (solo la referencia) | HU-17-C17 | S7-T05 |
| CA-308 | Modificado (solo la referencia) | HU-17-C7, HU-17-C17 | S7-T05 |
| CA-309 | Modificado (solo la referencia) | HU-17-C12, HU-17-C13 | S7-T05 |
| CA-310 | Modificado (solo la referencia) | HU-17-C17 | S7-T05 |
| CA-311 | Modificado (solo la referencia) | HU-17-C18 | S7-T05 |
| CA-312 | Modificado (solo la referencia) | HU-17-C18 | S7-T05 |
| CA-313 | Modificado (solo la referencia) | HU-17-C20 | S7-T05 |
| CA-314 | Modificado (solo la referencia) | HU-17-C20, HU-18-C14 | S7-T03 |
| CA-315 | Eliminado | HU-17-C7, HU-17-C19 | S7-T03 |
| CA-316 | Nuevo | HU-18-C4 | S7-T01 |
| CA-317 | Nuevo | HU-18-C4 | S7-T01 |
| CA-318 | Nuevo | HU-18-C4, HU-18-C5, HU-18-C15 | S7-T01 |
| CA-319 | Nuevo | HU-18-C4, HU-18-C5, HU-18-C15 | S7-T01 |
| CA-320 | Nuevo | HU-18-C8, HU-18-C15 | S7-T01 |
| CA-321 | Nuevo | HU-18-C4, HU-18-C8, HU-18-C15 | S7-T01 |
| CA-322 | Nuevo | HU-18-C6, HU-18-C8, HU-18-C15 | S7-T01 |
| CA-323 | Nuevo | HU-18-C3, HU-18-C7 | S7-T03 |
| CA-324 | Nuevo | HU-18-C1 | S7-T02 |
| CA-325 | Nuevo | HU-18-C7 | S7-T02 |
| CA-326 | Nuevo | HU-18-C4, HU-18-C11 | S7-T05 |
| CA-327 | Nuevo | HU-18-C9 | S7-T05 |
| CA-328 | Nuevo | HU-17-C6, HU-18-C2, HU-18-C9 | S7-T04 |
| CA-329 | Nuevo | HU-18-C10 | S7-T04 |
| CA-330 | Nuevo | HU-18-C10 | S7-T04 |
| CA-331 | Nuevo | HU-18-C10 | S7-T04 |
| CA-332 | Nuevo | HU-18-C12 | S7-T06 |
| CA-333 | Nuevo | HU-18-C12 | S7-T06 |
| CA-334 | Nuevo | HU-18-C13 | S7-T03 |
| CA-335 | Nuevo | HU-18-C12 | S7-T06 |

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:** HU-18. Objetivo cumplido. No queda ninguna historia pendiente en el backlog.
- **Vuelven al backlog, y por qué:** ninguna.
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
  - **Tests y mypy:** 506 tests en verde. `mypy app` sin errores en 7 ficheros.
  - **`qa-tester`:** OK con avisos, 0 KO y 6 WARNING. En OK los 92 CA del sprint: 20 nuevos, 62 modificados y 10 eliminados. Sin
    hallazgos de PEP 8. Los tests anteriores se adaptaron por la excepción del sprint 07, sin cambiar lo que comprueban de la API.
  - **`criticator` (`final`):** APTO CON RIESGOS, sin BLOQUEANTE. Los 15 criterios de HU-18 tienen CA, tarea y test, y los 317 CA en
    vigor tienen test. Sus hallazgos:
    - **R1 (RIESGO RÚBRICA), sigue vigente:** `pytest` necesita un PostgreSQL preparado: servidor, dos bases de datos y `.env`. Ver
      "Rama de entrega", más abajo.
    - **I1:** faltaba el resultado de la prueba a mano. Resuelto: está justo debajo.
    - **I2:** variables sobrantes en `.env.example`. Resuelto (commit `87afd5b`).
    - **I3:** "Pendientes de la spec" del backlog, atrasado. Corregido en este cierre.
    - **S1 y S2:** sin acción.
  - **Rúbrica:** cubiertos los cinco criterios, con el riesgo R1 en el 5.
- **Prueba a mano con PostgreSQL parado de verdad (P-63, HU-18-C3 y HU-18-C9):**
  - **Parado, con la API en marcha:** `GET /empleados` dio 500 (comprobado por la sesión principal) y el alta de "Prueba Dos" dio 500
    (lo dice el humano). "Prueba Dos" está guardada porque el humano ya la había enviado antes, con PostgreSQL en marcha.
  - **Al volver PostgreSQL:** la API respondió 200 sin reiniciarla (lo dice el humano). No se fijó en si seguían los datos.
  - **Al arrancar la API de nuevo después de la parada:** los dos empleados seguían ahí (lo comprobó la sesión principal, no el
    humano).
- **Decisión del humano sobre los avisos del `qa-tester`:** ignorar W1 a W4 y W6. No se corrigen ni se anotan como deuda o historias.
  - **W1:** ningún CA ni test comprueba las claves primarias ni la ajena de la sección 4 de la spec. Existen: la sesión principal las
    consultó en el servidor.
  - **W2:** si la conexión se abre y falla `SET lock_timeout`, `conectar()` no la cierra de forma explícita.
  - **W3:** con varios servidores en la dirección, si el primero acepta y no contesta, se agotan los 5 segundos sin probar el segundo.
  - **W4:** `crear_tablas()` fallaría sobre una tabla `empleados` sin clave primaria; la API nunca llega ahí.
  - **W5, resuelto:** `README.md` describía SQLite; ya describe PostgreSQL (commit `c7af98f`).
  - **W6:** algunos nombres de tests dicen "fichero"; el glosario de la spec lo admite.
- **Rama de entrega:** el humano decide entregar `postgresql`, la rama principal de esta versión, y no `entrega`, que propuso el
  `criticator` como alternativa a avisar al evaluador. Por eso conviene avisarle de que `pytest` necesita PostgreSQL; `README.md`
  explica la preparación. Al escribir este cierre faltan la unión de `sprint-07` a `postgresql` y la etiqueta `cierre-07`, que hará
  el humano.
- **Deuda técnica:** ninguna anotada, por la decisión del humano sobre los avisos.
- **Qué ha funcionado:** (propuestas; las revisa el humano)
  - El plan pasó una sola vez por el `criticator`, y sus hallazgos se corrigieron juntos en la spec v7.3.
  - El código no tuvo que volver atrás en los pasos 5 a 8: ningún KO ni BLOQUEANTE.
- **Qué cambiar en el próximo sprint:** es el `último sprint`; valen si se retoma el proyecto. (propuestas; las revisa el humano)
  - Numerar sin repetir los pasos de una prueba a mano y decir en cada uno si PostgreSQL está parado o en marcha. Unas instrucciones
    con dos "punto 2" causaron una confusión.
  - Decir en cada paso de una prueba a mano qué hay que mirar y anotar, también los datos y no solo el código de respuesta. En esta no
    se supo si los datos seguían al volver PostgreSQL, y hubo que comprobarlo después.
