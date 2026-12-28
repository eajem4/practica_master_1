# Sprint 06

**Estado:** Cerrado
**Inicio:** 2026-12-28
**Cierre:** 2026-12-28

El humano aprobó el objetivo y la historia el 2026-12-28. Ese mismo día decidió que es el `último sprint`.

**Cambio de criterios (2026-12-28):** al revisar la spec v6.0, el humano aceptó P-47 a P-52 y rechazó P-53. En HU-17 se
precisan C12, C13 y C15 y se añaden C17 a C20. El objetivo y la historia no cambian.

**Revisión de la spec v6.2 (2026-12-28):** el humano aceptó C15, C17 a C20, P-54 y P-55. También aceptó una salvedad, que
precisa C4 y C13, y un caso rebuscado que es `WARNING`, no KO: un corte de pocos bytes que no se detecta al arrancar. El
detalle está en las notas de HU-17.

## Objetivo

El responsable de personal seguirá usando la API igual que hasta ahora, pero con los empleados y los contratos guardados en
una base de datos SQLite, que no pierde datos ni los deja a medias si la API se reinicia o falla un guardado.

## Historias

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-17 | Guardar los datos en una base de datos SQLite | M | Terminada |

El detalle y los criterios están en `docs/backlog.md`.

**No es un sprint del enunciado:** es una idea del humano, que se aparta del `empleados.json` que pide el enunciado. La
decisión está recogida en `AGENTS.md`. La rúbrica no nombra el JSON; ya está cubierta y no puede empeorar.

## Avisos para el arquitecto

- **Reglas que cambian:** están en "Choca con" de HU-17. Las antiguas no se borran: se marcan como sustituidas y se crean
  otras con el siguiente número libre.
- **Las respuestas no cambian (C2):** ni datos, ni orden, ni avisos. Las únicas novedades son que las consultas también pueden
  recibir el error de un guardado que falla (C12) y que un bloqueo puede retrasar la respuesta unos 5 segundos (C20).
- **Daño con la API en marcha (C12, C13, C17):** no se comprueba la base de datos entera en cada petición; eso solo se hace al
  arrancar. Hay que corregir P-53, RN-40, los CA que dependen de ellas y las tareas.
- **CA que hablan del fichero JSON:** hay que decidir uno a uno si siguen valiendo, se modifican o se eliminan, y anotarlo en
  el historial de la spec. La excepción de `AGENTS.md` permite adaptar cómo preparan y leen los datos los tests, no cambiar lo que
  comprueban de la API: para eso tiene que cambiar antes su CA.
- **Sin migración:** no hay datos antiguos. El directorio empieza vacío.

**Qué pasa en cada caso:**

| Caso | Al arrancar | Con la API en marcha |
|------|-------------|----------------------|
| El fichero no existe | Se crea vacío (C8); si no se puede, no arranca (C15) | Error, y no se crea otro (C12, C13) |
| Está dañado | No arranca y queda idéntico (C7, C9, C10) | Si el daño afecta a los datos que necesita la petición: error, y queda idéntico (C12, C13). Si no, la petición funciona y los cambios se guardan (C17) |
| Otro programa lo tiene bloqueado para leer | Espera unos 5 segundos (C20); si sigue bloqueado, no arranca y queda idéntico (C16) | Espera unos 5 segundos (C20); si sigue bloqueado, error, y queda idéntico; al desbloquearse se sigue trabajando (C12 a C14) |
| La API no tiene permiso para leerlo | No arranca y queda idéntico (C16) | Error, y queda idéntico; al recuperar el permiso se sigue trabajando (C12 a C14) |
| Se puede leer, pero no escribir | Arranca (C18) | Las consultas responden; los cambios dan error y no guardan nada (C18). Si es por un bloqueo, antes esperan unos 5 segundos (C20) |
| Falla un guardado | — | Error, sin nada a medias (C4, C5), con la salvedad de C13 si tampoco se puede deshacer |

## Regresión en este sprint

Vale la excepción del sprint 06 de `AGENTS.md`: hasta que termine el paso 5, los tests anteriores pueden estar en rojo,
también por un error. Al terminar el paso 5, toda la suite tiene que estar en verde.

## Fuera del sprint

- Pasar a la base de datos los datos de un `empleados.json` anterior: no hay datos que migrar.
- Reparar una base de datos dañada: la API avisa y no la toca.
- Proteger los datos ante un corte de luz, que sigue fuera de alcance.
- Cambios en las respuestas de la API, o consultas y filtros nuevos.

## Tareas

Las cuatro tareas son de HU-17. Las reglas nuevas son RN-35 a RN-40 de la spec. No hace falta ninguna dependencia nueva.

### S6-T01 — Crear la base de datos

- **Qué:** apuntar `storage.RUTA_DB` a `db/empleados.db`, añadir `storage.crear_tablas()` y usarla al arrancar solo si el
  fichero no existe, de modo que el fichero aparezca completo o no aparezca.
- **Ficheros:** modifica `app/storage.py` y `app/main.py`
- **Criterios:** CA-281, CA-284, CA-285. Eliminado: CA-50
- **Hecho cuando:** pasan los tests de esos CA e importar `app` no crea ningún fichero.

### S6-T02 — Leer los datos de la base de datos

- **Qué:** responder a cada consulta leyendo de la base de datos solo los datos que necesita (sección 5 de la spec), sin copia en
  memoria, y comprobar el fichero entero solo al arrancar: no arranca si está dañado, bloqueado o sin permiso de lectura.
  Desaparecen `storage.reset()`, `storage.cargar()` y la lectura del JSON.
- **Ficheros:** modifica `app/storage.py`, `app/main.py` y `app/models.py`
- **Criterios:** CA-24, CA-28, CA-30, CA-32 a CA-34, CA-37, CA-38, CA-40, CA-41, CA-137 a CA-139, CA-141, CA-143, CA-146,
  CA-206, CA-220, CA-222, CA-224, CA-282, CA-283, CA-286 a CA-288, CA-302, CA-303, CA-314, CA-315. Eliminados: CA-25, CA-31,
  CA-136, CA-166, CA-167, CA-219, CA-221. CA-288 protege la creación de S6-T01, pero necesita arrancar con un fichero que ya existe
- **Hecho cuando:** pasan los tests de esos CA y los de S6-T01.

### S6-T03 — Guardar los cambios en la base de datos

- **Qué:** guardar cada alta, actualización, baja, registro, corrección y anulación entera o nada, y quitar lo que quede del
  JSON en el código, los comentarios y las docstrings.
- **Ficheros:** modifica `app/storage.py` y `app/models.py`; `app/routers/empleados.py` y `app/routers/contratos.py`, si hace
  falta
- **Criterios:** CA-10, CA-11, CA-26, CA-27, CA-29, CA-48, CA-49, CA-79, CA-80, CA-95, CA-98, CA-99, CA-102, CA-107, CA-108,
  CA-131, CA-133 a CA-135, CA-175, CA-176, CA-190, CA-193, CA-194, CA-199, CA-204, CA-207, CA-208, CA-223, CA-289 a CA-291,
  CA-304, CA-305
- **Hecho cuando:** pasan los tests de esos CA, los de S6-T02 y todos los de los sprints anteriores.

### S6-T04 — Fallos de la base de datos con la API en marcha

- **Qué:** responder 500, sin crear ni modificar nada, a la petición que no puede leer o guardar los datos que necesita, o que los
  encuentra no válidos, y seguir trabajando cuando el fichero vuelve a servir. Un daño en otros datos no la hace fallar. Si solo
  falla la escritura, las consultas responden y un 404 o un 409 prevalecen. Ante un bloqueo, espera unos 5 segundos. Única
  salvedad a "sin crear ni modificar nada": un guardado que falla y no se puede deshacer (RN-39).
- **Ficheros:** modifica `app/storage.py`; `app/main.py` y los de `app/routers/`, si hace falta
- **Criterios:** CA-292 a CA-301, CA-306 a CA-313
- **Hecho cuando:** pasan los tests de esos CA y la suite completa está en verde.

### Avisos para el desarrollador

- **Creación (CA-288):** SQLite deja un fichero de 0 bytes si se interrumpe mientras crea la base de datos, y ese fichero está
  dañado (HU-17-C9). Hay que crearla con otro nombre en la misma carpeta y ponerle el definitivo al final. `.gitignore` ya
  excluye `db/*.tmp`. Ponerle el definitivo no debe sustituir un fichero que haya aparecido mientras tanto: en Linux,
  `os.replace` y `Path.rename` lo sustituyen sin avisar; `os.link`, en cambio, falla si ya existe.
- **Abrir sin crear (CA-292):** `sqlite3.connect` crea el fichero si no existe. Hay que abrirlo de forma que falle. Tampoco
  sirve abrirlo siempre como solo lectura: después de una interrupción, SQLite necesita escribir para recuperar los datos
  (CA-289).
- **Sin comprobación aparte (CA-306, CA-307, CA-310):** la comprobación del fichero entero es solo del arranque. En una petición
  se validan las filas que lee, nada más (P-53, P-54).
- **Fichero cortado (CA-293):** en una petición no hace falta comprobarlo aparte. SQLite anota en la cabecera cuántas páginas
  tiene el fichero y, si falta al menos una entera (4096 bytes), rechaza cualquier lectura: por eso fallan las doce peticiones.
  Si falta menos, lo lee, y el daño solo afecta a la última página: falla la petición que necesita esos datos (RN-40).
- **Comprobación al arrancar (CA-30, CA-33):** `PRAGMA integrity_check` no basta. Con un corte de 1 a 20 bytes no detecta nada,
  aunque el `tipo` del primer contrato haya quedado como `'tempora\x00'`. Hay que validar también todas las filas.
  Si todas siguen siendo válidas, se acepta que el corte no se detecte: no se añade otra comprobación (RN-38).
- **Clasificar los errores al arrancar (CA-286, CA-287, CA-315):** la clase del error no basta. `sqlite3` lanza
  `OperationalError` por un bloqueo o una falta de permiso, que son "No se puede leer", pero también por un texto que no es UTF-8,
  que es un daño (RN-35).
- **Leer antes de reservar la escritura (CA-311 a CA-313):** el 404 y el 409 se deciden antes de empezar a escribir. La lectura
  tiene que haber terminado al empezar la escritura: si se escribe dentro de una transacción que ya ha leído, SQLite falla en el
  acto, sin esperar los 5 segundos.
- **Enteros (CA-302, CA-303, CA-305):** `sqlite3` lanza `OverflowError` con un entero de más de 64 bits. Al buscar un id es un
  404; al guardar el siguiente, un 500. El id siguiente lo calcula la API, porque SQLite asigna otro cualquiera al llegar al
  límite.
- **Texto (CA-304 y los de búsqueda por nombre):** `LOWER`, `NOCASE` y `LIKE` de SQL solo entienden las mayúsculas ASCII. Se
  compara en Python (P-20, RN-33).

### Fase roja

Para el `tester`:

- **Excepción del sprint 06:** se adaptan `tests/conftest.py`, `tests/utilidades.py` y las líneas que leen o escriben el JSON,
  sin cambiar lo que cada test comprueba de la API. `storage.reset()` y `storage.cargar()` desaparecen. Como
  `storage.crear_tablas()` aún no existe, en esta fase toda la suite puede estar en rojo, también por un error.
- **CA que cambian solo en la referencia:** su test solo se toca para adaptarlo a SQLite.
- **Permisos (CA-285, CA-287, CA-296, CA-298, CA-300):** `root` puede leer y escribir igualmente, y entonces el test no
  prueba nada. Después de quitar el permiso, el test comprueba con una lectura o una escritura directa que se ha perdido y, si
  no, se omite con el motivo. No basta con mirar si el usuario es `root`. El permiso se restaura siempre al terminar. En el
  informe hay que decir cuántos se han omitido: **para dar por comprobados esos CA, la suite tiene que ejecutarse al menos una
  vez con un usuario normal**, también en el paso 7.
- **Bloqueos (CA-286, CA-295, CA-297, CA-299, CA-311 a CA-314):** no dependen del usuario, así que nunca se omiten. Los cuatro
  primeros pueden tardar unos 5 segundos cada uno (P-52). En CA-313 y CA-314, otro hilo suelta el bloqueo 1 segundo después; su
  conexión se abre con `check_same_thread=False`, y no se comprueba el tiempo de respuesta. El
  contenido del fichero se lee antes de bloquear y después de desbloquear: en Linux, abrirlo y cerrarlo en el mismo proceso
  puede soltar el bloqueo.
- **Interrupciones (CA-288, CA-289):** se ejecutan en otro proceso, con `SIGXFSZ` en su acción por defecto (`SIG_DFL`), porque
  Python la ignora. El límite de tamaño afecta a cualquier fichero, también a los `.pyc`: si se pone antes de importar la API, el
  proceso puede morir por la misma señal sin llegar a la base de datos. Por eso:
  - el límite se pone después de importar `app`: en CA-288, justo antes de arrancar la API; en CA-289, justo antes de la petición;
  - la salida del proceso va a una tubería, no a un fichero;
  - el test comprueba que al menos en un caso el proceso ha terminado por esa señal y que, siempre que termina así, ha quedado un
    fichero temporal o un `-journal` en la carpeta del fichero de datos. Se mira antes de volver a arrancar la API.
- **Datos que las tablas no admiten:** se usan las "tablas sin restricciones" de la sección 7 de la spec. En CA-294 y CA-306 a
  CA-310, la API arranca con ellas y con datos válidos, y el daño se hace después.

### Cobertura

| CA | Cambio | Historia | Tarea |
|----|--------|----------|-------|
| CA-10 | Modificado (solo la referencia) | HU-01-C6, HU-17-C3 | S6-T03 |
| CA-11 | Modificado (solo la referencia) | HU-01-C6 | S6-T03 |
| CA-24 | Modificado (solo la referencia) | HU-03-C1 | S6-T02 |
| CA-25 | Eliminado | HU-03-C1 | S6-T02 |
| CA-26 | Modificado (solo la referencia) | HU-03-C2 | S6-T03 |
| CA-27 | Modificado (solo la referencia) | HU-03-C2 | S6-T03 |
| CA-28 | Modificado (solo la referencia) | HU-03-C3, HU-17-C8 | S6-T02 |
| CA-29 | Modificado | HU-03-C3, HU-17-C8 | S6-T03 |
| CA-30 | Modificado | HU-03-C4, HU-17-C7, HU-17-C19 | S6-T02 |
| CA-31 | Eliminado | HU-03-C4 | S6-T02 |
| CA-32 | Modificado (solo la referencia) | HU-03-C4, HU-17-C7 | S6-T02 |
| CA-33 | Modificado | HU-03-C4, HU-17-C9 | S6-T02 |
| CA-34 | Modificado | HU-03-C4, HU-17-C9 | S6-T02 |
| CA-37 | Modificado (solo la referencia) | HU-03-C1 | S6-T02 |
| CA-38 | Modificado (solo la referencia) | HU-03-C1 | S6-T02 |
| CA-40 | Modificado | HU-03-C4, HU-17-C9 | S6-T02 |
| CA-41 | Modificado | HU-03-C4, HU-17-C9 | S6-T02 |
| CA-48 | Modificado (solo la referencia) | HU-03-C2, HU-17-C4 | S6-T03 |
| CA-49 | Modificado (solo la referencia) | HU-01-C6, HU-17-C5 | S6-T03 |
| CA-50 | Eliminado | HU-03-C3 | S6-T01 |
| CA-79 | Modificado (solo la referencia) | HU-06-C4 | S6-T03 |
| CA-80 | Modificado (solo la referencia) | HU-06-C4, HU-17-C3 | S6-T03 |
| CA-95 | Modificado (solo la referencia) | HU-06-C4, HU-17-C4 | S6-T03 |
| CA-98 | Modificado (solo la referencia) | HU-07-C3 | S6-T03 |
| CA-99 | Modificado (solo la referencia) | HU-07-C3, HU-17-C3 | S6-T03 |
| CA-102 | Modificado (solo la referencia) | HU-07-C3, HU-17-C4 | S6-T03 |
| CA-107 | Modificado (solo la referencia) | HU-08-C7 | S6-T03 |
| CA-108 | Modificado (solo la referencia) | HU-08-C7, HU-17-C3 | S6-T03 |
| CA-131 | Modificado (solo la referencia) | HU-08-C7, HU-17-C4, HU-17-C5 | S6-T03 |
| CA-133 | Modificado (solo la referencia) | HU-08-C7 | S6-T03 |
| CA-134 | Modificado (solo la referencia) | HU-08-C7 | S6-T03 |
| CA-135 | Modificado (solo la referencia) | HU-08-C7, HU-08-C31 | S6-T03 |
| CA-136 | Eliminado | HU-08-C8 | S6-T02 |
| CA-137 | Modificado | HU-08-C4, HU-08-C30, HU-17-C9 | S6-T02 |
| CA-138 | Modificado | HU-08-C9, HU-08-C30, HU-17-C9 | S6-T02 |
| CA-139 | Modificado | HU-08-C6, HU-08-C10, HU-08-C12, HU-08-C14, HU-08-C30, HU-17-C9 | S6-T02 |
| CA-141 | Modificado (solo la referencia) | HU-09-C2 | S6-T02 |
| CA-143 | Modificado (solo la referencia) | HU-09-C4 | S6-T02 |
| CA-146 | Modificado (solo la referencia) | HU-08-C31, HU-09-C1 | S6-T02 |
| CA-166 | Eliminado | HU-08-C30 | S6-T02 |
| CA-167 | Eliminado | HU-08-C24, HU-08-C25, HU-08-C30 | S6-T02 |
| CA-175 | Modificado (solo la referencia) | HU-12-C1, HU-12-C6 | S6-T03 |
| CA-176 | Modificado (solo la referencia) | HU-12-C6, HU-17-C3 | S6-T03 |
| CA-190 | Modificado (solo la referencia) | HU-12-C6, HU-12-C14, HU-17-C4 | S6-T03 |
| CA-193 | Modificado (solo la referencia) | HU-13-C1, HU-13-C14 | S6-T03 |
| CA-194 | Modificado (solo la referencia) | HU-13-C3, HU-17-C3 | S6-T03 |
| CA-199 | Modificado (solo la referencia) | HU-13-C3, HU-13-C27, HU-17-C4 | S6-T03 |
| CA-204 | Modificado | HU-13-C14, HU-13-C19, HU-13-C29 | S6-T03 |
| CA-206 | Modificado (solo la referencia) | HU-13-C9 | S6-T02 |
| CA-207 | Modificado (solo la referencia) | HU-13-C1, HU-13-C3, HU-13-C26 | S6-T03 |
| CA-208 | Modificado (solo la referencia) | HU-13-C1, HU-13-C3, HU-13-C26 | S6-T03 |
| CA-219 | Eliminado | HU-13-C10 | S6-T02 |
| CA-220 | Modificado | HU-13-C11, HU-13-C25 | S6-T02 |
| CA-221 | Eliminado | HU-13-C11, HU-13-C25 | S6-T02 |
| CA-222 | Modificado (solo la referencia) | HU-13-C23 | S6-T02 |
| CA-223 | Modificado (solo la referencia) | HU-13-C14, HU-13-C23 | S6-T03 |
| CA-224 | Modificado | HU-08-C30, HU-13-C1 | S6-T02 |
| CA-281 | Nuevo | HU-17-C8 | S6-T01 |
| CA-282 | Nuevo | HU-17-C10 | S6-T02 |
| CA-283 | Nuevo | HU-17-C11 | S6-T02 |
| CA-284 | Nuevo | HU-17-C15, HU-17-C19 | S6-T01 |
| CA-285 | Nuevo | HU-17-C15 | S6-T01 |
| CA-286 | Nuevo | HU-17-C16, HU-17-C19, HU-17-C20 | S6-T02 |
| CA-287 | Nuevo | HU-17-C16 | S6-T02 |
| CA-288 | Nuevo | HU-17-C6, HU-17-C8 | S6-T02 |
| CA-289 | Nuevo | HU-17-C6 | S6-T03 |
| CA-290 | Nuevo | HU-17-C1 | S6-T03 |
| CA-291 | Nuevo | HU-17-C4 | S6-T03 |
| CA-292 | Nuevo | HU-17-C12, HU-17-C13 | S6-T04 |
| CA-293 | Nuevo | HU-17-C12, HU-17-C13 | S6-T04 |
| CA-294 | Nuevo | HU-17-C12, HU-17-C13, HU-17-C17 | S6-T04 |
| CA-295 | Nuevo | HU-17-C12, HU-17-C13, HU-17-C20 | S6-T04 |
| CA-296 | Nuevo | HU-17-C12, HU-17-C13 | S6-T04 |
| CA-297 | Nuevo | HU-17-C14 | S6-T04 |
| CA-298 | Nuevo | HU-17-C14 | S6-T04 |
| CA-299 | Nuevo | HU-17-C2, HU-17-C4, HU-17-C18, HU-17-C20 | S6-T04 |
| CA-300 | Nuevo | HU-17-C2, HU-17-C4, HU-17-C18 | S6-T04 |
| CA-301 | Nuevo | HU-17-C2, HU-17-C12 | S6-T04 |
| CA-302 | Nuevo | HU-17-C2 | S6-T02 |
| CA-303 | Nuevo | HU-17-C2 | S6-T02 |
| CA-304 | Nuevo | HU-17-C2 | S6-T03 |
| CA-305 | Nuevo | HU-17-C4 | S6-T03 |
| CA-306 | Nuevo | HU-17-C17 | S6-T04 |
| CA-307 | Nuevo | HU-17-C17 | S6-T04 |
| CA-308 | Nuevo | HU-17-C7, HU-17-C17 | S6-T04 |
| CA-309 | Nuevo | HU-17-C12, HU-17-C13 | S6-T04 |
| CA-310 | Nuevo | HU-17-C17 | S6-T04 |
| CA-311 | Nuevo | HU-17-C18 | S6-T04 |
| CA-312 | Nuevo | HU-17-C18 | S6-T04 |
| CA-313 | Nuevo | HU-17-C20 | S6-T04 |
| CA-314 | Nuevo | HU-17-C20 | S6-T02 |
| CA-315 | Nuevo | HU-17-C7, HU-17-C19 | S6-T02 |

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:** HU-17. Objetivo cumplido. No queda ninguna historia pendiente en el backlog.
- **Vuelven al backlog, y por qué:** ninguna.
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
  - **Tests y mypy:** 500 tests en verde, 0 omitidos, con un usuario normal, en unos 41 segundos. `mypy app` sin errores en 7
    ficheros.
  - **`qa-tester` (spec v6.3):** OK con avisos, 0 KO y 13 WARNING. En OK los 92 CA del sprint: 35 nuevos, 49 modificados y 8
    eliminados. Sin hallazgos de estilo ni nada fuera de la spec. No ha visto que los tests anteriores hayan dejado de
    comprobar nada de la API.
  - **`criticator` (`final`):** APTO, sin BLOQUEANTE. Definición de hecho cumplida. Sus hallazgos:
    - **I1:** no estaba claro en qué rama se entrega. Resuelto por el humano: ver "Rama", más abajo.
    - **I2:** textos superados en el backlog. Corregido en este cierre.
    - **S2:** si algún día se reabre la spec, precisar lo que señalan W-7 y W-9.
    - **S3:** SQLite en lugar de `empleados.json`. Es una decisión del humano, ya explicada en `README.md`.
  - **Rúbrica:** cubiertos los cinco criterios.
- **Decisiones del humano sobre los avisos:** dejar el código como está y completar `README.md` con W-2, W-3 y W-4 (hecho).
  - **W-4, resuelto:** `README.md` ya explica qué hacer con el fichero `-journal` al copiar o restaurar.
  - **W-10 y W-11:** el humano decide ignorarlos; no se corrigen ni se anotan como deuda.
  - **W-13, ya aceptado al aprobar la spec:** al arrancar puede no detectarse un corte de pocos bytes (RN-38).
  - **Diario huérfano:** acepta que la API borre un `-journal` sin base de datos al crear la nueva. No tiene CA propio; lo
    ampara HU-17-C8.
- **Rama:** `sprint-06` se unirá a la rama `sqlite`, y `entrega` se queda como está, con la versión JSON del enunciado. Al
  escribir este cierre faltan la unión y la etiqueta `cierre-06`, que hará el humano.
- **Deuda técnica:** no hay historias para ella; el humano ha decidido dejar el código como está.
  - **W-1:** si dos procesos arrancan a la vez sin base de datos, comparten `empleados.db.tmp` y puede fallar el arranque. En
    400 intentos, falló uno de los dos en 110 y los dos en 7. Ninguna base de datos quedó corrupta.
  - **W-5:** un fichero WAL huérfano, dejado por otro programa, hace reaparecer datos antiguos en una base de datos nueva.
  - **W-6:** si las columnas están declaradas con otras mayúsculas, el arranque falla con un `KeyError` en lugar del aviso de
    la spec. No toca el fichero.
  - **W-7:** una restricción `CHECK` ajena que no se cumple se da por daño, aunque RN-35 dice que las restricciones no se
    miran.
  - **W-8:** con tablas ajenas que tienen una columna extra `NOT NULL` o un `REFERENCES` sin clave única, la API arranca, pero
    da 500 al escribir.
  - **W-9:** RN-35 y P-48 son ambiguas si hay un texto que no es UTF-8 en una columna desconocida.
  - **W-12:** si la carpeta `db/` no tiene permiso de búsqueda, el aviso es "No se puede crear" en lugar de "No se puede leer".
  - **Limitaciones ya documentadas en `README.md`:** dos procesos que escriben a la vez pueden repetir un email o deshacer una
    anulación (W-2), y la API no puede crear la base de datos en discos sin enlaces duros, como los exFAT (W-3, simulado).
  - **Sin probar:** Windows, Python 3.13, `root`, un disco exFAT real y rutas de red.
- **Qué ha funcionado:** (propuestas; las revisa el humano)
  - El `criticator` probó con `sqlite3` lo que el `arquitecto` había supuesto y encontró una afirmación falsa.
  - El `tester` validó los tests con un prototipo desechable, y el `desarrollador` los puso en verde sin cambiar ninguno.
  - Ningún KO ni BLOQUEANTE en los pasos 7 y 8.
- **Qué cambiar en el próximo sprint:** es el `último sprint`; valen si se retoma el proyecto. (propuestas; las revisa el
  humano)
  - Que el `arquitecto` pruebe lo que afirma sobre una herramienta, como SQLite, antes de escribirlo en la spec, y no lo deje
    como suposición.
  - Preguntar al humano cuánto hay que comprobar antes de escribir los CA que dependen de ello. Rechazó P-53 por comprobar
    demasiado, y la spec pasó por las versiones 6.0 a 6.3 antes de aprobarse.
  - Validar los tests con un prototipo desechable cuando un sprint cambie la tecnología de base.
