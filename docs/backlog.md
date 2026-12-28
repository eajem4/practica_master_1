# Backlog

Origen: `docs/PA01_act1.md` y las ideas del humano. El sprint 0 (esqueleto) no tiene historias.

## Resumen

| ID | Historia | Prioridad | Tamaño | Estado |
|----|----------|-----------|--------|--------|
| HU-01 | Dar de alta a un empleado | Alta | M | Terminada (sprint 01) |
| HU-02 | Consultar un empleado | Alta | S | Terminada (sprint 01) |
| HU-03 | Recuperar los datos al arrancar | Alta | S | Terminada (sprint 01) |
| HU-04 | Listar los empleados | Alta | S | Terminada (sprint 02) |
| HU-05 | Filtrar el listado de empleados | Alta | S | Terminada (sprint 02) |
| HU-06 | Actualizar un empleado | Alta | M | Terminada (sprint 03) |
| HU-07 | Dar de baja a un empleado | Alta | S | Terminada (sprint 03) |
| HU-08 | Registrar un contrato de un empleado | Alta | M | Terminada (sprint 04) |
| HU-09 | Listar los contratos de un empleado | Alta | S | Terminada (sprint 04) |
| HU-10 | Ver solo los contratos vencidos | Alta | S | Terminada (sprint 04) |
| HU-11 | Consultar un contrato | Media | S | Terminada (sprint 05) |
| HU-12 | Corregir un contrato | Media | M | Terminada (sprint 05) |
| HU-13 | Anular un contrato | Media | M | Terminada (sprint 05) |
| HU-14 | Ver los contratos que terminan entre dos fechas | Media | S | Terminada (sprint 05) |
| HU-15 | Buscar empleados por nombre | Media | S | Terminada (sprint 05) |
| HU-16 | Ver los contratos solapados | Baja | M | Terminada (sprint 05) |
| HU-17 | Guardar los datos en una base de datos SQLite | Alta | M | Terminada (sprint 06) |
| HU-18 | Guardar los datos en PostgreSQL | Alta | M | Terminada (sprint 07) |

Estados: Pendiente, En sprint NN, Terminada (sprint NN), Descartada.

El orden de la tabla es el orden propuesto. HU-01 a HU-10 son `Alta` porque las pide el enunciado. HU-11 a HU-16
son **ideas del humano** (2026-12-28), que también confirmó su prioridad: ni el enunciado ni la rúbrica las exigen.
HU-17 también es idea suya (2026-12-28), con prioridad `Alta` confirmada por él. HU-18 es otra idea suya (2026-12-28),
descrita en `docs/criterios-postgresql.md`, también con prioridad `Alta` confirmada por él.

## Ajustes pendientes

Cambios que no alteran el comportamiento de la API. No son historias: siguen la norma "Ajuste" de
`AGENTS.md` y se hacen cuando los pida el humano.

Ninguno. Ya están hechos:

- **Sprint 04:** W-2 y `disallow_untyped_defs`.
- **Sprint 05:** declarar en la documentación de la API (`/docs`) el 422 de la consulta de contratos solapados.

## Pendientes de la spec

Cambios de la spec o de los tests que no alteran el comportamiento de la API. No son historias, porque el
usuario no gana nada nuevo, ni ajustes, porque tocan la spec o los tests. Los lleva a la spec el `arquitecto`.

No queda nada pendiente: la spec v7.3 recoge todas las historias terminadas. Lo que W-7 y W-9 señalaban en el cierre de
`docs/sprints/sprint-06.md` era sobre SQLite y ya no se aplica: RN-41 sustituye a RN-35, y P-48 sigue en vigor con PostgreSQL.

## Cobertura del enunciado

| Requisito o criterio de la rúbrica | Historias |
|------------------------------------|-----------|
| Python 3.13 o 3.14 con FastAPI | Sprint 0 y todas las historias |
| Estructura recomendada: arranque, modelos, almacenamiento, `routers/empleados.py`, `tests/test_empleados.py` | Sprint 0, HU-01 |
| Estructura recomendada: `routers/contratos.py`, `tests/test_contratos.py` | HU-08 |
| Empleado: id, nombre, email, cargo (desarrollador, analista, manager, soporte) y activo | HU-01 |
| Contrato: id_contrato, id_empleado, fecha_inicio, fecha_fin, salario_anual y tipo (indefinido, temporal, prácticas) | HU-08 |
| `POST /empleados`: alta, devuelve 201 | HU-01 |
| `GET /empleados`: listado con filtro por cargo o por activo | HU-04, HU-05 |
| `GET /empleados/{id}`: detalle, 404 si no existe | HU-02 |
| `PUT /empleados/{id}`: actualización | HU-06 |
| `DELETE /empleados/{id}`: baja lógica (activo=False) | HU-07 |
| `POST /empleados/{id}/contratos`: registrar un contrato | HU-08 |
| `GET /empleados/{id}/contratos`: listar contratos, con filtro `vencidos=true` | HU-09, HU-10 |
| Persistencia en `empleados.json`: carga al iniciar | HU-03; HU-17 cambia el fichero JSON por SQLite, y HU-18, SQLite por PostgreSQL |
| Persistencia en `empleados.json`: guarda tras cada cambio | HU-01, HU-06, HU-07, HU-08; HU-17 cambia el fichero JSON por SQLite, y HU-18, SQLite por PostgreSQL |
| Prueba con pytest: alta correcta de empleado | HU-01 |
| Prueba con pytest: validación rechazada (email inválido o cargo no permitido) | HU-01 |
| Prueba con pytest: listado con filtros | HU-05 |
| Prueba con pytest: registro de contrato de un empleado existente | HU-08 |
| Rúbrica 1. Modelo Empleado | HU-01 |
| Rúbrica 2. Modelo Contrato y relación con Empleado | HU-08 |
| Rúbrica 3. Endpoints CRUD de empleados | HU-01, HU-02, HU-04, HU-05, HU-06, HU-07 |
| Rúbrica 4. Endpoints de contratos | HU-08, HU-09, HU-10 |
| Rúbrica 5. Pruebas con pytest (al menos cuatro, todas en verde) | HU-01, HU-05, HU-08 |

Las pruebas no tienen historia propia: la definición de hecho de `AGENTS.md` las exige en cada una.

## Ideas del humano, fuera del enunciado

Las pidió el humano el 2026-12-28, con el enunciado ya cubierto por completo. No cuentan para la rúbrica.

| Idea | Historias |
|------|-----------|
| Contratos que terminan entre dos fechas, de todos los empleados | HU-14 |
| Buscar empleados por nombre | HU-15 |
| Consultar, corregir y anular un contrato | HU-11, HU-12, HU-13 |
| Avisar de contratos solapados | HU-16 |
| Guardar los datos en SQLite en vez de en un fichero JSON | HU-17 |
| Guardar los datos en PostgreSQL en vez de en SQLite, con la conexión configurada fuera del código | HU-18 |

El humano dio el motivo de HU-15 y confirmó el beneficio ("para…") de las demás el 2026-12-28.

**Efecto en lo que evalúa la rúbrica:**
- **Listado de contratos de un empleado (criterio 4):** HU-13 deja de mostrar los anulados. Sin contratos anulados
  responde igual que hasta ahora (HU-13-C8).
- **Datos del contrato (criterio 2):** siguen estando los seis que pide el enunciado. La marca de anulado solo se ve
  en los contratos anulados (HU-13-C14).
- **Listado de empleados (criterio 3):** HU-15 añade un filtro opcional; sin él, responde igual.
- **Persistencia:** HU-17 se aparta del enunciado, que pide `empleados.json`. Ninguno de los cinco criterios de la rúbrica
  nombra el JSON, y las respuestas no cambian. Es una decisión del humano, recogida en `AGENTS.md`. HU-18 también se
  aparta, con PostgreSQL, y es igualmente una decisión suya recogida ahí.
- **Pruebas (criterio 5):** la rúbrica pide que todas pasen al ejecutar `pytest`. Desde HU-18 hace falta un PostgreSQL en
  marcha con la base de datos de los tests: sin él, la suite no se puede ejecutar. El proyecto no usa Docker ni scripts para
  prepararlo: lo hace el humano por su cuenta. `README.md` explica qué hace falta. El humano ha decidido entregar la rama
  `postgresql`, así que el riesgo sigue vigente y conviene avisar al evaluador. La versión del enunciado, en la rama `entrega`,
  no cambia.
- **Modelo Empleado (criterio 1):** HU-18 rechaza además un nombre con el carácter nulo. Lo que pide la rúbrica no cambia.

## Detalle

Las dudas se numeran `D-xx`. Mientras una historia tenga dudas, no está preparada. Las opciones
recomendadas no están decididas: al resolverlas el humano, pasan a ser criterios. El 2026-12-27 el
humano resolvió D-01 a D-23, y el 2026-12-28, D-24 a D-37, estas catorce con la opción recomendada. Todas son
ya criterios. No queda ninguna abierta.

### HU-01 — Dar de alta a un empleado

Como responsable de personal, quiero dar de alta a un empleado para tenerlo en el directorio.

**Criterios**
- **HU-01-C1:** si envío nombre "Ana López", email "ana@empresa.com" y cargo "desarrollador", el
  empleado queda registrado y recibo sus datos completos: id, nombre, email, cargo y activo.
- **HU-01-C2:** se admiten los cargos desarrollador, analista, manager y soporte.
- **HU-01-C3:** si el email no es válido (por ejemplo, "ana-empresa"), el alta se rechaza y no se
  guarda nada.
- **HU-01-C4:** si el cargo no está permitido (por ejemplo, "director"), el alta se rechaza y no se
  guarda nada.
- **HU-01-C5:** si falta el nombre, el email o el cargo, el alta se rechaza y no se guarda nada.
- **HU-01-C6:** si paro la API justo después del alta y la vuelvo a arrancar, el empleado sigue ahí.
- **HU-01-C7:** el id es un número entero que asigna el sistema: el primer empleado recibe el 1, el
  segundo el 2, y así sucesivamente. Un id nunca se reutiliza.
- **HU-01-C8:** todo empleado queda activo al darlo de alta. Si el alta incluye "activo" en falso, no
  se rechaza: se ignora ese dato y el empleado queda activo.
- **HU-01-C9:** si ya hay un empleado con el email "ana@empresa.com", el alta de otro con
  "ANA@empresa.com" se rechaza y no se guarda nada, aunque el primero esté de baja.
- **HU-01-C10:** si el nombre está vacío o solo tiene espacios, el alta se rechaza y no se guarda nada.
- **HU-01-C11:** si el alta incluye un id, no se rechaza: se ignora ese dato y el empleado recibe el
  id que le toca. Por ejemplo, si el primer alta incluye el id 50, el empleado recibe el 1.

**Choca con:** nada
**Datos ya guardados:** no afecta; es el primer formato de datos del proyecto.
**Dudas:** ninguna.
**Nota (sprint 01):** los límites de lectura (RN-15 y P-21 de la spec) son una excepción a estos
criterios en casos extremos. Los criterios no cambian.

### HU-02 — Consultar un empleado

Como responsable de personal, quiero consultar un empleado por su id para ver sus datos.

**Criterios**
- **HU-02-C1:** si consulto el id de un empleado registrado, recibo su id, nombre, email, cargo y
  activo, tal como se guardaron.
- **HU-02-C2:** si consulto un id que no existe (por ejemplo, el de un directorio vacío), se me indica
  que el empleado no existe.

**Choca con:** nada
**Datos ya guardados:** no afecta; solo consulta.
**Dudas:** ninguna. Necesita HU-01 terminada o en el mismo sprint.
**Nota (sprint 01):** los límites de lectura (RN-15 y P-21 de la spec) son una excepción a estos
criterios en casos extremos. Los criterios no cambian.

### HU-03 — Recuperar los datos al arrancar

Como responsable de personal, quiero que la API recupere al arrancar lo que ya estaba guardado para
no tener que volver a introducirlo.

**Criterios**
- **HU-03-C1:** si hay tres empleados guardados y arranco la API, están los tres, con los mismos
  datos y sin duplicados.
- **HU-03-C2:** si después de arrancar doy de alta a otro empleado, su id no coincide con ninguno de
  los guardados y los anteriores se conservan.
- **HU-03-C3:** si el fichero de datos no existe, la API arranca con el directorio vacío.
- **HU-03-C4:** si el fichero de datos está dañado (por ejemplo, cortado a la mitad), la API no
  arranca, avisa del problema y no modifica el fichero, para no perder datos.

**Choca con:** nada
**Datos ya guardados:** se conservan sin cambios.
**Dudas:** ninguna. Necesita HU-01 terminada o en el mismo sprint.

### HU-04 — Listar los empleados

Como responsable de personal, quiero ver el listado de empleados para conocer la plantilla.

**Criterios**
- **HU-04-C1:** si hay tres empleados activos, el listado los muestra a los tres, cada uno con id,
  nombre, email, cargo y activo.
- **HU-04-C2:** si no hay empleados, recibo un listado vacío, no un error.
- **HU-04-C3:** si hay dos empleados activos y uno de baja, el listado sin filtros muestra a los tres.
- **HU-04-C4:** el listado sin filtros sale ordenado por id, de menor a mayor: si los empleados están
  guardados en el orden 3, 1, 2, el listado los muestra en el orden 1, 2, 3.

El único caso de rechazo, incluir en la consulta un dato distinto de cargo y activo, está en HU-05-C8.

**Choca con:** nada
**Datos ya guardados:** no afecta; solo consulta.
**Dudas:** ninguna. Necesita HU-01 terminada o en el mismo sprint.

### HU-05 — Filtrar el listado de empleados

Como responsable de personal, quiero filtrar el listado por cargo o por activo para encontrar antes a
quien busco.

**Criterios**
- **HU-05-C1:** con dos desarrolladores y un analista, si filtro por cargo "desarrollador" recibo solo
  a los dos desarrolladores.
- **HU-05-C2:** si filtro por activo, recibo solo a los activos; si filtro por no activo, solo a los
  que están de baja.
- **HU-05-C3:** si ningún empleado cumple el filtro, recibo un listado vacío, no un error.
- **HU-05-C4:** si filtro por un cargo no permitido (por ejemplo, "director"), la consulta se rechaza.
- **HU-05-C5:** puedo usar los dos filtros a la vez: con un desarrollador activo, otro de baja y un
  analista activo, si filtro por cargo "desarrollador" y por activo recibo solo al primero.
- **HU-05-C6:** si filtro por activo con un valor no válido (por ejemplo, "quizás"), la consulta se
  rechaza.
- **HU-05-C7:** el listado filtrado también sale ordenado por id, de menor a mayor: si están guardados,
  en este orden, un desarrollador con id 3, un analista con id 2 y un desarrollador con id 1, al filtrar
  por cargo "desarrollador" recibo primero el 1 y después el 3.
- **HU-05-C8:** si la consulta incluye un dato distinto de cargo y activo (por ejemplo, "puesto"), se
  rechaza, aunque los filtros sean correctos.
- **HU-05-C9:** si la consulta repite un filtro, solo cuenta el último valor: si envío cargo "analista" y
  después cargo "soporte", recibo solo a los de soporte.
- **HU-05-C10:** al filtrar por activo también valen las formas equivalentes de P-25: con "1" recibo solo a
  los activos y con "0", solo a los que están de baja.

**Choca con:** nada
**Datos ya guardados:** no afecta; solo consulta.
**Dudas:** ninguna. Necesita HU-04 terminada o en el mismo sprint.
**Nota (sprint 02):** C8 se añadió al cerrar el sprint. Recoge lo que el humano ya había decidido en P-26 y
comprueba CA-75.
**Nota (sprint 03):** C9 y C10 se añadieron al planificar. Recogen lo que el humano ya aprobó en P-24 y P-25, y
la API ya lo cumplía; la historia sigue terminada. Desde el sprint 03 los comprueban CA-76 y CA-77.
**Nota (sprint 05):** desde HU-15, el nombre también es un filtro admitido: ya no es un dato desconocido para C8 ni
para HU-04.

### HU-06 — Actualizar un empleado

Como responsable de personal, quiero actualizar los datos de un empleado para mantener el directorio
al día.

**Criterios**
- **HU-06-C1:** si cambio el cargo de Ana de "desarrollador" a "manager", al consultarla aparece como
  "manager" y conserva su id.
- **HU-06-C2:** si el email nuevo no es válido o el cargo no está permitido, el cambio se rechaza y el
  empleado queda como estaba.
- **HU-06-C3:** si el empleado no existe, se me indica y no se crea ninguno.
- **HU-06-C4:** si paro la API después del cambio y la vuelvo a arrancar, el cambio se mantiene.
- **HU-06-C5:** si el email nuevo ya lo tiene otro empleado, sin distinguir mayúsculas y aunque ese
  otro esté de baja, el cambio se rechaza y el empleado queda como estaba.
- **HU-06-C6:** si actualizo a Ana y mantengo su propio email, el cambio no se rechaza por repetido.
- **HU-06-C7:** si el nombre nuevo está vacío o solo tiene espacios, el cambio se rechaza y el
  empleado queda como estaba.
- **HU-06-C8:** hay que enviar siempre nombre, email, cargo y activo, aunque no cambien; si falta
  alguno (por ejemplo, activo), el cambio se rechaza y el empleado queda como estaba.
- **HU-06-C9:** puedo cambiar "activo" al actualizar: si Ana está de baja y la envío como activa,
  vuelve a estar activa.
- **HU-06-C10:** si la actualización incluye un id, no se rechaza: se ignora ese dato y el empleado
  conserva el suyo. Por ejemplo, si actualizo a Ana, que tiene el id 1, y envío el id 7, se guardan
  los demás cambios y Ana sigue con el 1.
- **HU-06-C11:** si la actualización incluye un dato desconocido, no se rechaza: se ignora ese dato, como
  en el alta. Por ejemplo, si actualizo a Ana, que es "desarrollador", y envío el cargo "manager" y el
  apodo "Anita", junto con los demás datos obligatorios, Ana queda como "manager" y el apodo no se guarda
  ni aparece al consultarla.
- **HU-06-C12:** si coinciden varios errores, se me avisa solo del primero en este orden: datos no válidos,
  empleado que no existe y email repetido. Por ejemplo, si actualizo un empleado que no existe con el email
  de Ana, se me indica que no existe; si además falta "activo", se me avisa de que los datos no son válidos.
- **HU-06-C13:** "activo" solo admite verdadero o falso: si Marta está de baja y la envío con el texto "true"
  o con el número 1, el cambio se rechaza y Marta queda como estaba.
- **HU-06-C14:** como excepción a C6, si el fichero de datos ya traía a Ana y a Luis con el mismo email y
  actualizo a Ana sin cambiar el suyo, el cambio se rechaza por email repetido y Ana queda como estaba.
- **HU-06-C15:** al actualizar recibo los datos completos del empleado, tal como quedan guardados: si cambio
  el cargo de Ana a "manager", recibo su id, nombre, email, cargo "manager" y activo, sin tener que
  consultarla después.

**Choca con:** nada
**Datos ya guardados:** solo cambia el empleado indicado; los demás quedan igual.
**Dudas:** ninguna. Necesita HU-01 y HU-02, ya terminadas.
**Nota (sprint 03):** pasa de `S` a `M`, como HU-01: tiene 15 criterios y repite las validaciones del alta.
C11 recoge la decisión del humano sobre D-19 al aprobar el sprint. C12, C13 y C14 se añadieron con el sprint
ya aprobado: recogen lo que el humano decidió en P-28, P-29 y P-30 al revisar la spec. C15 se añadió al cerrar:
recoge P-27, que el humano ya había aprobado, y lo comprueba CA-78.

### HU-07 — Dar de baja a un empleado

Como responsable de personal, quiero dar de baja a un empleado sin borrarlo para conservar su
historial.

**Criterios**
- **HU-07-C1:** si doy de baja a Ana, pasa a no activa, pero puedo seguir consultándola con el resto
  de sus datos intactos.
- **HU-07-C2:** si el empleado no existe, se me indica y no cambia nada.
- **HU-07-C3:** si paro la API después de la baja y la vuelvo a arrancar, Ana sigue de baja.
- **HU-07-C4:** si doy de baja a Ana cuando ya está de baja, se acepta sin error y sigue de baja.
- **HU-07-C5:** al dar de baja recibo los datos completos del empleado, tal como quedan guardados: si doy de
  baja a Ana, recibo su id, nombre, email y cargo de siempre, y activo en falso; si ya estaba de baja, también.

**Choca con:** nada
**Datos ya guardados:** no se borra ningún empleado; solo cambia "activo" en el indicado.
**Dudas:** ninguna. Necesita HU-01 y HU-02 terminadas o en el mismo sprint.
**Nota (sprint 03):** C5 se añadió al cerrar el sprint. Recoge P-27, que el humano ya había aprobado, y lo
comprueban CA-96 y CA-101.

### HU-08 — Registrar un contrato de un empleado

Como responsable de personal, quiero registrar un contrato de un empleado para tener constancia de su
relación laboral.

**Criterios**
- **HU-08-C1:** si registro para Ana un contrato "temporal" del 2026-01-01 al 2026-06-30 con salario
  anual de 24000.50, queda guardado y recibo sus datos completos: id_contrato, id_empleado (el de
  Ana), fecha_inicio, fecha_fin, salario_anual y tipo.
- **HU-08-C2:** se admiten los tipos indefinido, temporal y prácticas.
- **HU-08-C3:** un mismo empleado puede tener varios contratos, cada uno con su propio id_contrato.
- **HU-08-C4:** si el empleado no existe, el registro se rechaza y no se guarda nada.
- **HU-08-C5:** si el tipo no está permitido (por ejemplo, "becario"), el registro se rechaza y no se
  guarda nada.
- **HU-08-C6:** si falta la fecha de inicio, el salario o el tipo, o una fecha no existe (por ejemplo,
  2026-02-30), el registro se rechaza y no se guarda nada.
- **HU-08-C7:** si paro la API después del registro y la vuelvo a arrancar, el contrato sigue ahí.
- **HU-08-C8:** los empleados guardados antes de que existieran los contratos se siguen cargando con
  sus datos intactos y sin contratos.
- **HU-08-C9:** el id_contrato es un número entero que asigna el sistema, correlativo desde 1 y nunca
  reutilizado: si el primer contrato es de Ana y el segundo de Luis, reciben el 1 y el 2.
- **HU-08-C10:** si el tipo es temporal o prácticas y falta la fecha de fin, el registro se rechaza y
  no se guarda nada.
- **HU-08-C11:** si el tipo es indefinido, el contrato se acepta con fecha de fin o sin ella.
- **HU-08-C12:** si la fecha de fin es anterior a la de inicio (por ejemplo, del 2026-06-30 al
  2026-01-01), el registro se rechaza y no se guarda nada.
- **HU-08-C13:** un contrato que empieza y termina el mismo día se acepta.
- **HU-08-C14:** si el salario anual es cero o negativo, el registro se rechaza y no se guarda nada.
- **HU-08-C15:** si el empleado está de baja, el registro se rechaza y no se guarda nada.
- **HU-08-C16:** un empleado puede tener contratos con fechas solapadas: si Ana tiene uno del
  2026-01-01 al 2026-06-30, se acepta otro del 2026-03-01 al 2026-12-31.
- **HU-08-C17:** el tipo "prácticas" solo se admite con tilde; si envío "practicas", el registro se
  rechaza y no se guarda nada.
- **HU-08-C18:** si el registro incluye un id_contrato, no se rechaza: se ignora ese dato y el
  contrato recibe el que le toca. Por ejemplo, si el primer contrato incluye el 50, recibe el 1.
- **HU-08-C19:** si el registro incluye un id_empleado distinto del empleado para el que se registra,
  no se rechaza: se ignora ese dato. Por ejemplo, si registro un contrato para Ana (id 1) y envío el
  id_empleado 2, el contrato queda guardado para Ana, con id_empleado 1.
- **HU-08-C20:** si el registro incluye un dato desconocido, no se rechaza: se ignora ese dato. Por
  ejemplo, si registro para Ana un contrato correcto y envío además el departamento "Ventas", el contrato
  queda guardado y el departamento no se guarda ni aparece en los datos que recibo.
- **HU-08-C21:** el aviso dice por qué se rechaza: si el empleado no existe, "Empleado no encontrado"; si está
  de baja, "El empleado está de baja".
- **HU-08-C22:** si coinciden varios motivos de rechazo, se me avisa solo del primero en este orden: datos no
  válidos, empleado que no existe y empleado de baja. Por ejemplo, si envío el tipo "becario" para un empleado
  que no existe o para Marta, que está de baja, solo se me avisa de que el tipo no es válido.
- **HU-08-C23:** si hay varios datos no válidos, se me avisa de todos a la vez: con el tipo "becario" y el
  salario 0, el aviso incluye los dos. Lo que depende de un dato no válido no se comprueba: con el tipo
  "becario" y sin fecha de fin, solo se me avisa del tipo.
- **HU-08-C24:** la fecha de fin aparece siempre en los datos del contrato: si registro uno indefinido sin
  ella, la recibo sin valor (`null`), no desaparece.
- **HU-08-C25:** enviar la fecha de fin sin valor (`null`) equivale a no enviarla: se acepta si el tipo es
  indefinido; si es temporal o prácticas, el registro se rechaza y no se guarda nada.
- **HU-08-C26:** las fechas solo se admiten como texto con la forma AAAA-MM-DD, por ejemplo "2026-06-30". Si
  envío una fecha con hora ("2026-06-30T00:00:00") o un número (1782777600), el registro se rechaza y no se
  guarda nada.
- **HU-08-C27:** el salario anual debe ser un número: si envío el texto "24000.5", verdadero, `null` o un valor
  infinito, el registro se rechaza y no se guarda nada.
- **HU-08-C28:** el salario anual no tiene límite de decimales ni se redondea: si envío 24000.555, recibo
  24000.555.
- **HU-08-C29:** el salario anual no tiene un máximo: un contrato correcto con salario 5000000 se acepta.
- **HU-08-C30:** si el fichero de datos trae un contrato de un empleado que no existe, un id_contrato repetido o
  un contrato con datos que se rechazarían al registrarlo (por ejemplo, salario 0), se considera dañado: la API
  no arranca, avisa del problema y no modifica el fichero.
- **HU-08-C31:** los contratos de un empleado de baja se conservan: si doy de baja a Ana, los suyos siguen
  guardados, y si el fichero ya trae un contrato de Marta, que está de baja, la API arranca y puedo consultarlo.

**Choca con:** RN-07, que exigía que la lista de contratos estuviera vacía: un fichero con contratos se trataba
como dañado y la API no arrancaba. El humano aprobó cambiarla el 2026-12-27 y aceptó que la sustituya RN-20: el
fichero de datos admite contratos si son válidos, y uno con la lista vacía sigue funcionando igual. Qué hacer
con los contratos incoherentes lo decide P-38 (C30 y C31). Desde el sprint 05, RN-28 sustituye a RN-20 (HU-13).
**Datos ya guardados:** los empleados existentes se conservan y empiezan sin contratos (C8).
**Dudas:** ninguna. Necesita HU-01, ya terminada.
**Nota (sprint 01, actualizada en el 04):** tiene 31 criterios. El humano decidió hacerla en el
sprint 04 junto con HU-09 y HU-10, sin dividirla. C20 recoge la decisión del humano sobre D-20. C21 a C31 se
añadieron con el sprint ya aprobado: recogen lo que el humano decidió en P-31 (C21), P-32 (C22 y C23), P-33 (C24
y C25), P-34 (C26), P-35 (C27 a C29) y P-38 (C30 y C31). Los códigos de respuesta están en P-31 y P-32. C30 y C31
están aquí y no en HU-03, ya terminada, porque el fichero admite contratos desde esta historia.

### HU-09 — Listar los contratos de un empleado

Como responsable de personal, quiero ver los contratos de un empleado para conocer su historial
laboral.

**Criterios**
- **HU-09-C1:** si Ana tiene dos contratos y Luis uno, al consultar los de Ana recibo solo los dos
  suyos, con todos sus datos.
- **HU-09-C2:** si el empleado existe pero no tiene contratos, recibo un listado vacío, no un error.
- **HU-09-C3:** si el empleado no existe, se me indica que no existe.
- **HU-09-C4:** los contratos salen ordenados por id_contrato, de menor a mayor: si los de Ana están
  guardados en el orden 3, 1, 2, los recibo en el orden 1, 2, 3.
- **HU-09-C5:** si la consulta incluye un dato desconocido (por ejemplo, "tipo"), se rechaza.
- **HU-09-C6:** si la consulta incluye un dato desconocido y además el empleado no existe, se me avisa solo del
  dato desconocido; que el empleado no existe se me indica cuando la consulta es correcta.

**Choca con:** nada
**Datos ya guardados:** no afecta; solo consulta.
**Dudas:** ninguna. Necesita HU-08 terminada o en el mismo sprint.
**Nota (sprint 04):** C4 y C5 recogen las decisiones del humano sobre D-21 y D-22. `vencidos` no es un dato
desconocido para C5: es el filtro de HU-10, que se hace en el mismo sprint. C6 se añadió con el sprint ya
aprobado: recoge lo que el humano decidió en P-36.
**Nota (sprint 05):** desde HU-13, C1 no incluye los contratos anulados, y pedir los anulados ya no es un dato
desconocido para C5.

### HU-10 — Ver solo los contratos vencidos

Como responsable de personal, quiero ver solo los contratos vencidos de un empleado para saber cuáles
han terminado.

**Criterios**
- **HU-10-C1:** si Ana tiene un contrato que terminó hace un año y otro que termina dentro de un año,
  al pedir los vencidos recibo solo el primero.
- **HU-10-C2:** si no tiene ninguno vencido, recibo un listado vacío, no un error.
- **HU-10-C3:** si el empleado no existe, se me indica que no existe.
- **HU-10-C4:** un contrato está vencido solo si su fecha de fin es anterior a hoy: el que terminó
  ayer aparece entre los vencidos; el que termina hoy, no.
- **HU-10-C5:** un contrato sin fecha de fin nunca está vencido.
- **HU-10-C6:** si pido los no vencidos (`vencidos=false`), recibo solo los que no han vencido,
  incluidos los que no tienen fecha de fin; si no uso el filtro, los recibo todos.
- **HU-10-C7:** con el filtro, los contratos también salen ordenados por id_contrato, de menor a mayor: si
  Ana tiene guardados, en este orden, el 3 (vencido), el 2 (no vencido) y el 1 (vencido), al pedir los
  vencidos recibo primero el 1 y después el 3.
- **HU-10-C8:** si la consulta incluye un dato desconocido (por ejemplo, "tipo"), se rechaza, aunque el
  filtro de vencidos sea correcto.
- **HU-10-C9:** si el filtro de vencidos tiene un valor no válido (por ejemplo, "quizás"), la consulta se
  rechaza.
- **HU-10-C10:** si el filtro de vencidos tiene un valor no válido y además el empleado no existe, se me avisa
  solo del filtro.
- **HU-10-C11:** "hoy" es la fecha local del equipo donde se ejecuta la API en el momento de cada consulta, no
  la del arranque: si un contrato termina el 2026-06-30, ese día no aparece entre los vencidos y al día
  siguiente sí, sin volver a arrancar la API.
- **HU-10-C12:** si envío el filtro de vencidos vacío, la consulta se rechaza; no equivale a no usarlo.
- **HU-10-C13:** si la consulta repite el filtro, solo cuenta el último valor: si envío vencidos "true" y
  después "false", recibo solo los no vencidos.
- **HU-10-C14:** también valen las formas equivalentes de P-25: con "1" recibo solo los vencidos y con "0", solo
  los no vencidos.

**Choca con:** nada
**Datos ya guardados:** no afecta; solo consulta.
**Dudas:** ninguna. Necesita HU-08 y HU-09 terminadas o en el mismo sprint.
**Nota (sprint 04):** C7, C8 y C9 recogen las decisiones del humano sobre D-21, D-22 y D-23. C10 a C14 se
añadieron con el sprint ya aprobado: recogen lo que el humano decidió en P-36 (C10), P-37 (C11) y P-39 (C12 a C14).
**Nota (sprint 05):** desde HU-13, el "todos" de C6 no incluye los contratos anulados, y pedir los anulados ya no es
un dato desconocido para C8.

### HU-11 — Consultar un contrato

Como responsable de personal, quiero consultar un contrato por su id_contrato para ver sus datos sin buscarlo entre
todos los del empleado.

**Origen:** idea del humano.

**Criterios**
- **HU-11-C1:** si consulto el contrato 1, que es de Ana, recibo sus datos completos, tal como se guardaron:
  id_contrato, id_empleado, fecha_inicio, fecha_fin, salario_anual y tipo.
- **HU-11-C2:** si consulto un id_contrato que no existe, se me indica que el contrato no existe.
- **HU-11-C3:** si el contrato es de Marta, que está de baja, también lo recibo.
- **HU-11-C4:** si el contrato no tiene fecha de fin, la recibo sin valor (`null`), como en HU-08-C24.
- **HU-11-C5:** si el contrato no existe, el aviso dice "Contrato no encontrado".
- **HU-11-C6:** si al consultar el contrato 1 añado a la consulta cualquier dato (por ejemplo, "tipo"), no se rechaza: se
  ignora y recibo el contrato igual.
- **HU-11-C7:** si el id_contrato no es un número entero (por ejemplo, "abc"), la consulta se rechaza por dato no válido, no
  porque el contrato no exista. Con el 0 o un número negativo, se me indica que el contrato no existe.

**Choca con:** nada en las `RN-xx` ni las `P-xx`. La spec (§2) dejaba fuera consultar un contrato por su id: el
humano aprobó cambiarlo el 2026-12-28.
**Datos ya guardados:** no afecta; solo consulta.
**Dudas:** ninguna. Necesita HU-08, ya terminada.
**Nota:** basta el id_contrato, sin indicar el empleado, porque es único en toda la empresa (HU-08-C9). Qué se recibe
si está anulado está en HU-13-C9.
**Nota (sprint 05):** C5 a C7 se añadieron con el sprint ya aprobado: recogen lo que el humano decidió en P-41 (C5), P-40
(C6) y P-05 (C7), que la spec extiende a los contratos. Las rutas están en P-40 y los códigos de respuesta, en P-41. Las
otras formas de escribir el id (P-12) y los límites de lectura (RN-15 y P-21) valen igual que al consultar un empleado,
también al corregir (HU-12) y al anular (HU-13).

### HU-12 — Corregir un contrato

Como responsable de personal, quiero corregir los datos de un contrato para arreglar un error sin tener que registrar
otro.

**Origen:** idea del humano.

**Criterios**
- **HU-12-C1:** si cambio el salario anual del contrato 1 de 24000.50 a 26000, recibo sus datos completos con el
  salario nuevo, y al consultarlo aparece igual. Conserva su id_contrato y su empleado.
- **HU-12-C2:** se pueden corregir la fecha de inicio, la fecha de fin, el salario anual y el tipo. Hay que enviarlos
  todos, aunque no cambien: si falta la fecha de inicio, el salario o el tipo, el cambio se rechaza y el contrato queda
  como estaba.
- **HU-12-C3:** los datos nuevos cumplen las mismas normas que al registrar (HU-08). Por ejemplo, con el tipo
  "becario", el salario 0, la fecha 2026-02-30, una fecha de fin anterior a la de inicio o un contrato temporal sin
  fecha de fin, el cambio se rechaza y el contrato queda como estaba.
- **HU-12-C4:** si el tipo es indefinido y no envío la fecha de fin, o la envío sin valor (`null`), el contrato queda
  sin fecha de fin, aunque antes la tuviera.
- **HU-12-C5:** si el contrato no existe, se me indica y no se crea ninguno.
- **HU-12-C6:** si paro la API después del cambio y la vuelvo a arrancar, el cambio se mantiene.
- **HU-12-C7:** un contrato no puede cambiar de id_contrato ni de empleado: si envío alguno de esos datos, no se
  rechaza, se ignora. Por ejemplo, si corrijo el contrato de Ana (id 1) y envío el id_empleado 2, sigue siendo de Ana.
- **HU-12-C8:** si envío un dato desconocido, no se rechaza: se ignora, y ni se guarda ni aparece.
- **HU-12-C9:** si coinciden varios errores, se me avisa primero de los datos no válidos, todos a la vez, y solo si son
  correctos, de que el contrato no existe.
- **HU-12-C10:** si con el cambio el contrato se solapa con otro del mismo empleado, se acepta, como en HU-08-C16.
- **HU-12-C11:** también se puede corregir un contrato de un empleado de baja: si cambio a 22000 el salario del contrato
  de Marta, que está de baja, el cambio se guarda y Marta sigue de baja.
- **HU-12-C12:** si el contrato que quiero corregir no existe, el aviso dice "Contrato no encontrado".
- **HU-12-C13:** si el id_contrato no es un número entero (por ejemplo, "abc"), el cambio se rechaza por dato no válido, no
  porque el contrato no exista.
- **HU-12-C14:** si el cambio no se puede guardar (por ejemplo, con el disco lleno), recibo un error y el contrato queda como
  estaba, tanto al consultarlo como en el fichero de datos.

**Choca con:** nada en las `RN-xx` ni las `P-xx`. La spec (§2) dejaba fuera modificar contratos: el humano aprobó
cambiarlo el 2026-12-28.
**Datos ya guardados:** solo cambia el contrato indicado; los demás contratos y los empleados quedan igual.
**Dudas:** ninguna. Necesita HU-11 terminada o en el mismo sprint.
**Nota:** C2, C7, C8 y C9 siguen lo que ya se hace al actualizar un empleado (HU-06) y al registrar un contrato (HU-08).
C11 recoge la decisión del humano sobre D-26. Qué pasa si el contrato está anulado o si se envía "anulado" está en
HU-13 (C16 a C19).
**Nota (sprint 05):** C12 a C14 se añadieron con el sprint ya aprobado: recogen lo que el humano decidió en P-41 (C12), P-05
(C13) y P-11 (C14, con RN-13), que la spec extiende a la corrección. El orden de los errores de P-41 ya estaba en C9 y en
HU-13-C17. Las rutas están en P-40 y los códigos de respuesta, en P-41.

### HU-13 — Anular un contrato

Como responsable de personal, quiero anular un contrato registrado por error, sin borrarlo, para que no cuente en los
listados y quede constancia de él.

**Origen:** idea del humano.

**Criterios**
- **HU-13-C1:** si anulo el contrato 1 de Ana, sigue guardado con todos sus datos y queda marcado como anulado. Al
  anularlo recibo sus datos completos, con esa marca.
- **HU-13-C2:** si el contrato no existe, se me indica y no cambia nada.
- **HU-13-C3:** si paro la API después de anularlo y la vuelvo a arrancar, sigue anulado.
- **HU-13-C4:** si anulo un contrato que ya está anulado, se acepta sin error y sigue anulado.
- **HU-13-C5:** el id de un contrato anulado no se reutiliza: si anulo el contrato 2, que es el último, el siguiente
  que registre recibe el 3.
- **HU-13-C6:** el listado de contratos de un empleado no muestra los anulados, tampoco al pedir los vencidos o los no
  vencidos: si el único contrato de Ana está anulado, recibo un listado vacío, no un error.
- **HU-13-C7:** puedo pedir los anulados en ese listado y recibo solo los anulados, cada uno con su marca: si Ana tiene
  el contrato 1 anulado y el 3 sin anular, recibo solo el 1. Si pido los no anulados, recibo solo el 3, igual que si no
  uso el filtro.
- **HU-13-C8:** si un empleado no tiene contratos anulados, su listado responde igual que hasta ahora, con el filtro de
  vencidos o sin él.
- **HU-13-C9:** si consulto por su id_contrato un contrato anulado, lo recibo, marcado como anulado.
- **HU-13-C10:** un fichero de datos guardado antes de esta historia se carga sin cambios, y ninguno de sus contratos
  está anulado.
- **HU-13-C11:** si el fichero de datos trae una marca de anulado que no es verdadero ni falso (por ejemplo, "quizás"),
  se considera dañado: la API no arranca, avisa del problema y no modifica el fichero.
- **HU-13-C12:** si al pedir los anulados envío un valor vacío o no válido (por ejemplo, "quizás"), la consulta se
  rechaza; si repito el filtro, solo cuenta el último valor.
- **HU-13-C13:** si al registrar un contrato envío que está anulado, no se rechaza: se ignora ese dato y el contrato
  queda sin anular.
- **HU-13-C14:** la marca de anulado solo aparece en los contratos anulados, en todas las respuestas y en el fichero de
  datos. Los demás conservan sus seis datos: si registro, corrijo, consulto o listo un contrato sin anular, no la veo.
- **HU-13-C15:** también se puede anular un contrato de un empleado de baja: si anulo el de Marta, que está de baja,
  queda anulado y Marta sigue de baja.
- **HU-13-C16:** un contrato anulado no se puede corregir: si envío datos correctos para el contrato 1, que está anulado,
  el cambio se rechaza, se me indica que está anulado y queda como estaba.
- **HU-13-C17:** si al corregir coinciden varios errores, se me avisa solo del primero en este orden: datos no válidos,
  contrato que no existe y contrato anulado. Por ejemplo, si envío el salario 0 para el contrato 1, que está anulado,
  solo se me avisa del salario.
- **HU-13-C18:** una anulación no se puede deshacer: si corrijo un contrato anulado y envío que no lo está, se rechaza
  como en C16 y sigue anulado. Si se anuló por error, se registra otro contrato, que recibe otro id_contrato.
- **HU-13-C19:** corregir no sirve para anular: si corrijo el salario del contrato 3, que no está anulado, y envío
  además que está anulado, se ignora ese dato, se guarda el salario nuevo y el contrato sigue sin anular.
- **HU-13-C20:** los filtros de anulados y de vencidos se combinan, y recibo solo los que cumplen los dos: si Ana tiene
  anulados el contrato 1, ya vencido, y el 2, que no ha vencido, y sin anular el 3, ya vencido, al pedir los anulados y
  vencidos recibo solo el 1; al pedir los vencidos, solo el 3.
- **HU-13-C21:** en el filtro de anulados también valen las formas equivalentes de P-25: con "1" recibo solo los anulados
  y con "0", solo los que no lo están.
- **HU-13-C22:** si el filtro de anulados tiene un valor no válido y además el empleado no existe, se me avisa solo del
  filtro.
- **HU-13-C23:** si el fichero de datos trae un contrato con la marca de anulado en falso, la API arranca, el contrato no
  está anulado y lo recibo con sus seis datos, sin la marca.
- **HU-13-C24:** el aviso dice por qué se rechaza: si el contrato que quiero anular no existe, "Contrato no encontrado"; si
  el que quiero corregir está anulado, "El contrato está anulado".
- **HU-13-C25:** en el fichero de datos, la marca de anulado solo admite verdadero o falso: con `null`, el número 1 o el
  texto "true" se considera dañado, como en C11. Una marca sin valor (`null`) no equivale a que falte.
- **HU-13-C26:** los demás cambios conservan los contratos anulados, con sus datos y su marca: si el contrato 1 está anulado,
  sigue igual en el fichero después de dar de alta, actualizar o dar de baja a un empleado y de registrar, corregir o
  anular otro contrato.
- **HU-13-C27:** si la anulación no se puede guardar (por ejemplo, con el disco lleno), recibo un error y el contrato sigue
  sin anular, tanto al consultarlo como en el fichero de datos.
- **HU-13-C28:** si el id_contrato no es un número entero (por ejemplo, "abc"), la anulación se rechaza por dato no válido, no
  porque el contrato no exista.
- **HU-13-C29:** si al registrar un contrato, o al corregir uno sin anular, envío una marca de anulado con un valor no válido
  (por ejemplo, "quizás"), tampoco se rechaza: se ignora, como en C13 y C19.

**Choca con:** el humano aprobó estos cambios el 2026-12-28. En la spec, RN-28, RN-29 y RN-30 sustituyen a RN-20, RN-24 y
RN-25:
- **RN-24**, HU-09-C1 y HU-10-C6: el listado sin filtro ya no muestra todos los contratos, sino todos menos los
  anulados.
- **RN-24**, HU-09-C5, HU-10-C8 y la ampliación de **P-26** a los contratos: `vencidos` deja de ser el único filtro
  admitido.
- **RN-25:** al pedir los vencidos o los no vencidos, los anulados no aparecen.
- **RN-20** y la sección 4 de la spec: los contratos tienen exactamente seis datos, y se añade la marca de anulado.
- **Rúbrica (criterios 2 y 4):** los sigue cumpliendo; ver "Efecto en lo que evalúa la rúbrica".

**Datos ya guardados:** se conservan sin migración: un contrato sin la marca no está anulado (C10). Al anular solo
cambia el contrato indicado.
**Dudas:** ninguna. Necesita HU-11 y HU-12 terminadas o en el mismo sprint.
**Nota:** C4 sigue a la baja de empleados (HU-07-C4); C11, a HU-08-C30; C12, a P-39, y C13, a HU-01-C8. Borrar
contratos de forma definitiva sigue fuera.
**Nota (2026-12-28):** recogen las decisiones del humano C14 (D-24), C7 (D-25), C15 (D-26), C16 (D-27) y C18 (D-28). Los
demás salen por coherencia: C17, de HU-08-C22 y HU-12-C9; C19, de C13 y HU-12-C8; C20, de HU-05-C5; C21, de HU-10-C14;
C22, de HU-10-C10, y C23, de C14.
**Consecuencia de C18:** si se anula por error un contrato de un empleado de baja, para registrar otro hay que volver a
activarlo antes (HU-06-C9), porque de baja no admite contratos nuevos (HU-08-C15). El humano lo aceptó el 2026-12-28.
**Nota (sprint 05):** C24 a C29 se añadieron con el sprint ya aprobado. Recogen lo que el humano decidió en P-41 (C24), P-42
(C25), P-11 (C27, con RN-13) y P-05 (C28), y lo que concretan RN-08 y RN-28 (C26) y RN-23 y RN-26 (C29). Las rutas y el
nombre del filtro están en P-40 y los códigos de respuesta, en P-41. HU-08-C30 vale también para los contratos anulados del
fichero.

### HU-14 — Ver los contratos que terminan entre dos fechas

Como responsable de personal, quiero ver los contratos de toda la empresa que terminan entre dos fechas para preparar a
tiempo las renovaciones y las salidas.

**Origen:** idea del humano.

**Criterios**
- **HU-14-C1:** si un contrato de Ana termina el 2026-06-30 y uno de Luis el 2026-12-31, al pedir los que terminan
  entre el 2026-06-01 y el 2026-07-31 recibo solo el de Ana, con todos sus datos.
- **HU-14-C2:** entran los que terminan justo en cualquiera de las dos fechas: el de Ana aparece entre el 2026-06-30 y
  el 2026-07-31 y entre el 2026-06-01 y el 2026-06-30.
- **HU-14-C3:** las dos fechas pueden ser la misma: entre el 2026-06-30 y el 2026-06-30 recibo el de Ana.
- **HU-14-C4:** también aparecen los contratos de empleados de baja.
- **HU-14-C5:** un contrato sin fecha de fin no aparece nunca.
- **HU-14-C6:** si no termina ninguno entre esas fechas, recibo un listado vacío, no un error.
- **HU-14-C7:** si la primera fecha es posterior a la segunda, la consulta se rechaza.
- **HU-14-C8:** si una fecha no existe (2026-02-30), está vacía o no tiene la forma AAAA-MM-DD, la consulta se rechaza.
- **HU-14-C9:** los contratos salen ordenados por id_contrato, de menor a mayor.
- **HU-14-C10:** si la consulta incluye un dato desconocido (por ejemplo, "tipo"), se rechaza; si repite una fecha, solo
  cuenta el último valor.
- **HU-14-C11:** los contratos anulados no aparecen si no los pido: si anulo el de Ana de C1, al repetir esa consulta
  recibo un listado vacío.
- **HU-14-C12:** las dos fechas son obligatorias: si falta la primera, la segunda o las dos, la consulta se rechaza.
- **HU-14-C13:** puedo pedir los anulados y recibo solo los anulados que terminan entre esas fechas, con su marca: con el
  de Ana de C1 anulado y otro de Luis sin anular que termina el 2026-07-15, entre el 2026-06-01 y el 2026-07-31 recibo
  solo el de Ana. El filtro admite y rechaza los mismos valores que en el listado de un empleado (HU-13-C12 y HU-13-C21).
- **HU-14-C14:** si hay varios datos no válidos, se me avisa de todos a la vez: si falta la primera fecha y la segunda es
  2026-02-30, el aviso incluye las dos. Que la primera sea posterior a la segunda solo se comprueba si las dos son
  válidas.

**Choca con:** nada en las `RN-xx` ni las `P-xx`. Es una consulta nueva y no cambia ninguna existente.
**Datos ya guardados:** no afecta; solo consulta.
**Dudas:** ninguna. Necesita HU-13 terminada o en el mismo sprint, por C11 y C13.
**Nota:** C3 y C7 siguen a HU-08-C12 y HU-08-C13; C5, a HU-10-C5; C8, a HU-08-C26 y P-23; C9 y C10, a los demás
listados, y C14, a HU-08-C23. C12 recoge la decisión del humano sobre D-29, y C13, sobre D-25. "vencidos" no es un filtro
de esta consulta: es un dato desconocido para C10.
**Nota (sprint 05):** P-40 y P-43 no añaden criterios: la ruta y los nombres de las fechas y del filtro están en P-40, y a qué
fecha se atribuye el error de C7, en P-43.

### HU-15 — Buscar empleados por nombre

Como responsable de personal, quiero buscar empleados por su nombre para encontrar a quien busco cuando hay muchos
empleados.

**Origen:** idea del humano, que también dio el motivo.

**Criterios**
- **HU-15-C1:** basta una parte del nombre: con "Ana López" y "Luis Pérez" registrados, si busco "lóp" recibo solo a Ana.
- **HU-15-C2:** no se distinguen mayúsculas ni tildes, ni en lo que busco ni en el nombre guardado: "lopez", "LÓPEZ" y
  "López" encuentran a "Ana López", y "lópez" encuentra a "Eva Lopez".
- **HU-15-C3:** se combina con los filtros de cargo y activo: si Ana López es desarrolladora y Juan López es analista,
  al buscar "lopez" con el cargo "analista" recibo solo a Juan.
- **HU-15-C4:** si no se filtra por activo, también aparecen los empleados de baja.
- **HU-15-C5:** si ningún nombre coincide, recibo un listado vacío, no un error.
- **HU-15-C6:** si el nombre buscado está vacío o solo tiene espacios, la consulta se rechaza.
- **HU-15-C7:** no cuentan los espacios del principio ni del final de lo que busco: " lopez " encuentra a "Ana López".
  Lo demás se busca seguido y en el mismo orden: "ana lopez" la encuentra y "lopez ana", no.
- **HU-15-C8:** los empleados salen ordenados por id, de menor a mayor.
- **HU-15-C9:** si la consulta repite el nombre, solo cuenta el último valor.
- **HU-15-C10:** si no busco por nombre, el listado responde igual que hasta ahora, y un dato desconocido (por ejemplo,
  "puesto") se sigue rechazando.
- **HU-15-C11:** la ñ equivale a la n: "munoz" encuentra a "Eva Muñoz", y "muñoz", a "Luis Munoz".
- **HU-15-C12:** tampoco cuentan los demás signos que se añaden a una letra, como la diéresis o la cedilla: "aguero"
  encuentra a "Juan Agüero", y "agüero", a "Rosa Aguero".
- **HU-15-C13:** da igual cómo esté escrita por dentro una letra con signo, en un solo carácter o como letra y signo
  separados: "lópez" encuentra a "Ana López" en cualquiera de las dos formas, y el nombre se muestra como está guardado.
- **HU-15-C14:** las letras con un trazo, como "ø" o "ł", son letras distintas, no una "o" o una "l" con signo: "sorensen" no
  encuentra a "Eva Sørensen", pero "SØRENSEN" sí; "lukasz" no encuentra a "Łukasz Gil".
- **HU-15-C15:** la "ß" equivale a "ss": "weiss" encuentra a "Eva Weiß", y "weiß", a "Luis Weiss".
- **HU-15-C16:** los espacios interiores cuentan tal cual: "ana lopez", con un espacio, no encuentra un nombre guardado con
  dos espacios entre "Ana" y "López".
- **HU-15-C17:** si busco solo un signo suelto, sin ninguna letra (por ejemplo, una tilde), la consulta se rechaza como si el
  nombre estuviera vacío.

**Choca con:** **RN-17** y **P-26** (y HU-05-C8), que rechazaban cualquier dato distinto de cargo y activo. El humano
aprobó el 2026-12-28 admitir también el nombre, y RN-32 sustituye a RN-17. La spec (§2) dejaba fuera buscar por nombre:
también aprobó cambiarlo. Buscar por email sigue fuera.
**Datos ya guardados:** no afecta; solo consulta. Los nombres se guardan y se muestran con sus tildes y mayúsculas.
**Dudas:** ninguna. Necesita HU-05, ya terminada.
**Nota:** C6 sigue a P-23 y a HU-01-C10; C7, al recorte de espacios del alta (P-03), y C8 y C9, a HU-05. C11 recoge la
decisión del humano sobre D-30, y C12 la extiende a los demás signos: el humano lo aceptó el 2026-12-28.
**Nota (sprint 05):** C13 a C17 se añadieron con el sprint ya aprobado: recogen lo que el humano decidió en P-44. C14 precisa
C12: el trazo de "ø" o "ł" no cuenta como signo añadido. P-44 pide además que ningún texto buscado haga fallar la API; no es
un criterio, porque la propia P-44 lo deja para la revisión del paso 7. El nombre del filtro está en P-40.

### HU-16 — Ver los contratos solapados

Como responsable de personal, quiero que se me avise de los contratos solapados de un mismo empleado para revisar si son
un error.

**Origen:** idea del humano.

**Criterios**
- **HU-16-C1:** dos contratos del mismo empleado se solapan si tienen al menos un día en común: si Ana tiene uno del
  2026-01-01 al 2026-06-30 y otro del 2026-03-01 al 2026-12-31, la consulta de solapes me avisa de los dos.
- **HU-16-C2:** el día de fin cuenta como día de contrato: si uno termina el 2026-06-30 y otro empieza ese mismo día, se
  solapan; si el segundo empieza el 2026-07-01, no.
- **HU-16-C3:** un contrato sin fecha de fin no termina nunca: uno indefinido desde el 2025-09-01 se solapa con otro del
  2026-01-01 al 2026-06-30, pero no con uno que terminó el 2025-08-31.
- **HU-16-C4:** los contratos de empleados distintos no se solapan entre sí, aunque coincidan sus fechas.
- **HU-16-C5:** los contratos anulados no cuentan: si anulo uno de los dos de C1, deja de haber aviso.
- **HU-16-C6:** también se avisa de los solapes de empleados de baja.
- **HU-16-C7:** si no hay ningún solape, recibo un listado vacío, no un error.
- **HU-16-C8:** los contratos solapados se siguen aceptando, y la respuesta al registrarlos o corregirlos no incluye el
  aviso: solo se ve en esta consulta.
- **HU-16-C9:** la consulta no tiene filtros: si incluye cualquier dato (por ejemplo, "tipo", "vencidos" o "anulados"),
  se rechaza.
- **HU-16-C10:** la consulta es de toda la empresa, sin indicar ningún empleado: si Ana y Luis tienen cada uno dos
  contratos solapados, recibo los dos avisos.
- **HU-16-C11:** recibo un aviso por cada pareja de contratos, con el id_empleado, los dos id_contrato, primero el menor, y
  el primer y el último día en común: si los de C1 son los contratos 1 y 3 de Ana (id 1), recibo el empleado 1, los
  contratos 1 y 3, y del 2026-03-01 al 2026-06-30.
- **HU-16-C12:** si ninguno de los dos termina, el último día en común aparece sin valor (`null`): con dos indefinidos sin
  fecha de fin, desde el 2025-09-01 y desde el 2026-01-01, el solape empieza el 2026-01-01 y no tiene último día.
- **HU-16-C13:** tres contratos de Ana que se solapan todos entre sí (1, 2 y 3) dan tres avisos: 1 y 2, 1 y 3, y 2 y 3.
- **HU-16-C14:** los avisos salen ordenados por id_empleado y después por id_contrato, primero el menor de la pareja y
  luego el mayor, siempre de menor a mayor: primero todos los de Ana (id 1), en el orden de C13, y después los de Luis
  (id 2), aunque sus contratos se registraran antes.
- **HU-16-C15:** también se avisa de los solapes que ya han pasado: si los dos contratos terminaron en 2024, el aviso
  aparece igual.
- **HU-16-C16:** los avisos corresponden a los datos actuales: si corrijo el segundo contrato de C1 para que empiece el
  2026-07-01, deja de haber aviso; si lo devuelvo al 2026-03-01, vuelve a aparecer.

**Choca con:** nada. HU-08-C16 y RN-23, que admiten contratos solapados, siguen vigentes (C8).
**Datos ya guardados:** no cambian. La consulta también avisa de los solapes que ya hubiera en ellos.
**Dudas:** ninguna. Necesita HU-12 y HU-13 terminadas o en el mismo sprint, por C16 y C5.
**Nota:** C2 sigue a la spec, que define la fecha de fin como el último día del contrato, y C6, a lo decidido para HU-14.
Recogen las decisiones del humano C10 (D-31), C11 a C14 (D-32) y C15 (D-33). C12 usa `null` como HU-08-C24.
**Nota (sprint 05):** P-40 y P-45 no añaden criterios: la ruta está en P-40 y los nombres de los datos del aviso, en P-45.

### HU-17 — Guardar los datos en una base de datos SQLite

Como responsable de personal, quiero que los empleados y los contratos se guarden en una base de datos SQLite, en vez de
en un fichero JSON, para que no se pierdan ni queden a medias si la API se reinicia o falla un guardado.

**Origen:** idea del humano.

**Criterios**
- **HU-17-C1:** los empleados y los contratos se guardan en la base de datos, y la API deja de usar el fichero JSON: si doy
  de alta a Ana y le registro un contrato, los dos quedan en la base de datos y no se crea ningún fichero JSON.
- **HU-17-C2:** todas las consultas y los cambios responden igual que antes, con los mismos datos, el mismo orden y los
  mismos avisos. Por ejemplo, el primer empleado recibe el id 1, y un email repetido se rechaza con el aviso de siempre.
- **HU-17-C3:** si paro la API y la vuelvo a arrancar, todo sigue igual: las altas, actualizaciones y bajas de empleados, y
  los contratos registrados, corregidos y anulados, estos con su marca.
- **HU-17-C4:** si un cambio no se puede guardar (por ejemplo, con el disco lleno), recibo el mismo error que hasta ahora y
  no queda nada a medias: los empleados y los contratos siguen como antes del cambio, también al volver a arrancar. Si
  tampoco se puede deshacer en ese momento, vale la salvedad de C13.
- **HU-17-C5:** después de un guardado que falla se puede seguir trabajando: si falla el alta de Eva, a la que le tocaba el
  id 4, y la repito cuando ya se puede guardar, recibe el 4.
- **HU-17-C6:** si la API se interrumpe de repente durante un guardado, al volver a arrancar están completos los datos de
  antes del cambio o los de después, nunca una mezcla.
- **HU-17-C7:** si la base de datos está dañada (por ejemplo, cortada a la mitad), la API no arranca, avisa del problema
  indicando qué fichero es y no lo modifica: queda idéntico.
- **HU-17-C8:** si al arrancar no existe el fichero de la base de datos, la API lo crea vacío, con su carpeta si falta, y
  arranca con el directorio vacío: el fichero ya está ahí antes de la primera alta. Si no puede crearlo, vale C15.
- **HU-17-C9:** la base de datos también está dañada, con lo que dice C7, si el fichero tiene 0 bytes, si le falta un dato
  obligatorio (por ejemplo, el email de Ana) o si trae datos que hoy impiden arrancar: un salario 0, un id repetido o un
  contrato de un empleado que no existe.
- **HU-17-C10:** si el fichero ya existe pero le falta una tabla, la de empleados o la de contratos, está dañado, con lo que
  dice C7: la tabla no se añade, la API no arranca y el fichero queda idéntico.
- **HU-17-C11:** dos empleados guardados con el mismo email no son un daño: la API arranca y muestra a los dos.
- **HU-17-C12:** con la API en marcha, una consulta o un cambio recibe el mismo error que un guardado que falla (C4) si no
  puede leer o guardar los datos que necesita, o si esos datos no son válidos. Pasa siempre que la base de datos se ha
  borrado, otro programa la tiene bloqueada para leer o la API ha perdido el permiso para leerla. Si está dañada, pasa solo
  cuando el daño afecta a los datos que necesita la petición (C17). En lugar de ese error nunca se recibe un listado vacío ni
  un aviso de que el empleado no existe.
- **HU-17-C13:** cuando una petición falla por lo que dice C12, la API no crea otra base de datos ni modifica la que hay: si
  se ha borrado, el fichero sigue sin existir; si está dañada, bloqueada o sin permiso de lectura, queda idéntico a como
  estaba antes de la petición. Única salvedad: si un guardado falla cuando ya se está modificando el fichero y tampoco se
  puede deshacer en ese momento, el fichero puede quedar modificado, con un fichero auxiliar al lado, hasta que SQLite
  recupera los datos anteriores al volver a abrirlo. No se pierde ni se mezcla ningún dato.
- **HU-17-C14:** si la base de datos estaba bloqueada o sin permiso de lectura y deja de estarlo, se puede seguir trabajando
  sin reiniciar la API, y están los datos de antes del bloqueo o de perder el permiso.
- **HU-17-C15:** si al arrancar la base de datos no existe y no se puede crear (por ejemplo, sin permiso en la carpeta o con
  el disco lleno), la API no arranca, avisa del problema indicando qué fichero es y no deja ningún fichero: el de la base de
  datos sigue sin existir. Si la API acababa de crear su carpeta, puede quedar vacía.
- **HU-17-C16:** si al arrancar la base de datos existe pero no se puede leer, porque otro programa la tiene bloqueada o
  porque la API no tiene permiso para leer el fichero, la API no arranca, avisa del problema indicando qué fichero es y no lo
  modifica: queda idéntico.
- **HU-17-C17:** un daño que aparece con la API en marcha en datos que una petición no necesita no la hace fallar, y mientras
  tanto se pueden guardar cambios. Por ejemplo, si otro programa pone a 0 el salario de un contrato de Ana, el listado de
  empleados responde con normalidad y el alta de Eva se guarda, pero consultar ese contrato da el error de C12. El daño se
  nota al usar esos datos o al reiniciar: entonces la API no arranca (C7).
- **HU-17-C18:** si la base de datos se puede leer pero no escribir, porque el fichero es de solo lectura o porque otro
  programa la tiene bloqueada solo para escribir, la API arranca, las consultas responden con normalidad y solo fallan los
  cambios, con el mismo error que un guardado que falla (C4) y sin guardar nada. Un cambio que ya se rechazaría por otro
  motivo recibe su aviso de siempre: por ejemplo, que el empleado no existe o que el email está repetido.
- **HU-17-C19:** al arrancar, el aviso distingue los tres problemas: la base de datos está dañada (C7), no se puede crear
  (C15) o no se puede leer (C16). Así, un bloqueo o una falta de permiso no hacen pensar que se han perdido los datos.
- **HU-17-C20:** si otro programa tiene bloqueada la base de datos, la API espera unos 5 segundos antes de fallar, tanto al
  arrancar (C16) como en una consulta o un cambio (C12, C18). Si el bloqueo termina durante la espera, arranca o responde con
  normalidad; si no, falla. Mientras espera, las demás peticiones también pueden tener que esperar.

**Choca con:** nada pendiente en la spec: la v6.3 ya describe SQLite, y `AGENTS.md` recoge la decisión del humano. Estos eran
los choques:
- **Reglas sustituidas o adaptadas en la spec:** RN-28 (formato JSON), RN-09 (los datos se cargan en memoria), RN-10 y P-06
  (cuándo se crea el fichero: el humano aprueba sustituir P-06 por C8; si no se puede crear, C15), RN-11, P-07, P-38 y P-42
  (qué es un fichero dañado: se mantiene la exigencia, C9 a C11; además, la API tampoco arranca en los casos de C15 y C16,
  aunque la base de datos no esté dañada), P-11 (el error al guardar se extiende a las consultas, C12) y RN-13 (el guardado
  seguro habla del fichero y de los datos en memoria; sus garantías siguen).
- **Spec v6.0 (borrador), ya corregida:** el humano rechazó P-53, que comprobaba la base de datos entera en cada petición y
  chocaba con C12, C13 y C17. La v6.3 recoge su decisión en P-53 y RN-40.
- **`AGENTS.md`, "Storage":** ya no choca. El humano ha precisado que, al arrancar, `storage.crear_tablas()` solo se usa si el
  fichero no existe, y que un fichero al que le falta una tabla está dañado, como dice C10 (D-35).
- **Reglas pensadas para un JSON:** P-13 y P-19 (campos desconocidos del fichero) y, en lo que dicen del fichero de datos,
  RN-15, P-18 y P-22 (límites).
- **Criterios de historias terminadas:** HU-03-C3 y C4, HU-06-C14, HU-08-C30 y C31, HU-12-C14 y HU-13-C10, C11, C14, C23,
  C25, C26 y C27 hablan del fichero de datos. No se reescriben: desde esta historia, ese fichero es la base de datos.
  HU-08-C8 y HU-13-C10 (ficheros JSON de versiones anteriores) dejan de aplicarse, porque no hay datos que migrar.
- **Enunciado:** pide `empleados.json`. La rúbrica no lo nombra; ver "Efecto en lo que evalúa la rúbrica".

**Datos ya guardados:** no hay datos antiguos que migrar, según el humano. Se empieza con el directorio vacío.
**Dudas:** ninguna.

**Nota:** recogen las decisiones del humano del 2026-12-28 C8 (D-34), C7 y C9 a C11 (D-35), C12 a C14 (D-36), y C15 y C16
(D-37). Ese mismo día el humano amplió C16, y después C12 a C14, a la falta de permiso para leer el fichero. El bloqueo y la
falta de permiso tienen dos casos: con la API en marcha valen C12 a C14, y al arrancar, C16. Si solo impiden escribir, vale
C18 en los dos.
**Nota (revisión de la spec v6.0, 2026-12-28):** el humano ha aceptado P-47 a P-52 y ha rechazado P-53.
- **En lugar de P-53:** al arrancar se sigue comprobando la base de datos entera (C7, C9 y C10 no cambian), pero con la API en
  marcha no se hace ninguna comprobación aparte. Lo recogen C12 y C13, precisados, y C17, que es la consecuencia aceptada.
- **Decisiones que pasan a criterios:** P-51 es C18; P-50 es C19 y la carpeta vacía de C15, y P-52 es C20. P-49 no añade
  ninguno: un id que ya no se puede guardar es un guardado que falla (C4).

**Nota (revisión de la spec v6.2, 2026-12-28):** decisiones del humano.
- **Criterios:** acepta C15 y C17 a C20 como están escritos, y la salvedad de RN-39 y RN-40 que recogen C4 y C13.
- **P-54 y P-55, aceptadas:** no añaden criterios, precisan C12 y C17. P-54 enumera los datos que necesita cada petición; por
  ejemplo, corregir un contrato dañado da error, no lo repara. Según P-55, un id repetido o un contrato de un empleado que no
  existe solo se detectan al arrancar.
- **Para el `qa-tester` y el `criticator`, caso rebuscado aceptado (`WARNING`, no KO):** al arrancar puede no detectarse que
  al fichero le faltan unos pocos bytes, si todas las filas siguen siendo válidas. No se añade ninguna comprobación. Si alguna
  fila deja de ser válida, sigue valiendo C7.

**Nota:** C5 y C6 no son nuevos: conservan lo que RN-13 ya garantiza. El corte de luz sigue fuera de alcance, como ahora.
**Aviso para el arquitecto:**
- Casos en los que C2 podría incumplirse al cambiar de almacenamiento: consultar un id entero muy grande que no existe, por
  ejemplo de 20 cifras, debe seguir indicando que no existe. Los emails se comparan como dice P-20 y los nombres, como dice
  RN-33.
- C6 vale también para la creación de C8: si se interrumpe, no debe quedar un fichero a medias que C9 o C10 den por dañado
  en el siguiente arranque. Tampoco debe quedar si la creación falla (C15).

### HU-18 — Guardar los datos en PostgreSQL

Como responsable de la API, quiero que los datos se guarden en PostgreSQL y que la conexión se configure fuera del código,
para poder usar un servidor de base de datos sin cambiar el programa.

**Origen:** idea del humano, descrita en `docs/criterios-postgresql.md`. Los criterios C1 a C12 son los suyos, con el mismo
número; C4, C10 y C12 incluyen además lo que él precisó el 2026-12-28, y C13 y C14 recogen otras dos decisiones suyas de ese día.
C15, y lo que se precisa en C4, C5, C7, C12 y C13, sale de las `P-xx` que aprobó después (ver la nota de la revisión de la spec).
El rol "responsable de la API" también lo ha puesto él.

**Criterios**

Datos:
- **HU-18-C1:** los empleados y los contratos se guardan en PostgreSQL, y la API deja de usar el fichero SQLite: si doy de
  alta a Ana y le registro un contrato, los dos quedan en PostgreSQL y no se crea ni se modifica ningún fichero SQLite.
- **HU-18-C2:** todas las consultas y los cambios responden igual que en el sprint 06, con los mismos datos, orden, códigos y
  mensajes. La única excepción es C10. Por ejemplo, un email repetido se rechaza con el aviso de siempre, y si falla el alta
  de Eva, a la que le tocaba el id 4, al repetirla recibe el 4.
- **HU-18-C3:** si paro la API, o PostgreSQL, y los vuelvo a arrancar, los datos siguen ahí.

Configuración:
- **HU-18-C4:** la dirección, el usuario y la contraseña se leen de la variable `DATABASE_URL`, que puede estar en `.env`. Si
  la variable ya existe en el sistema, manda sobre `.env`: con una dirección distinta en cada sitio, se usa la del sistema. Si
  la del sistema está vacía, la API no arranca (C5), aunque `.env` tenga una correcta. Solo se lee el `.env` de la carpeta desde
  la que se arranca la API: no se busca en otras. Las demás opciones que lleve la dirección se respetan, salvo los tiempos de
  espera, que son siempre los de C8, C11 y C14.
- **HU-18-C5:** si falta `DATABASE_URL` o está vacía, la API no arranca y el aviso dice qué variable falta. Si solo tiene
  espacios, cuenta como vacía.
- **HU-18-C6:** la contraseña no aparece en el código, en git, en los avisos ni en las respuestas. Por ejemplo, si la
  contraseña es incorrecta, el aviso de C8 no la muestra.

Arranque:
- **HU-18-C7:** si la base de datos existe pero no tiene ninguna de las dos tablas, la API las crea vacías. Si ya están las
  dos, no borra ni cambia nada. Si solo hay una, la API no arranca, avisa y no modifica la base de datos. Si no puede crearlas
  (por ejemplo, porque la base de datos es de solo lectura), no arranca, avisa y no deja ninguna de las dos.
- **HU-18-C8:** si no se puede conectar (servidor parado, contraseña incorrecta o base de datos inexistente), la API no
  arranca y avisa en unos 5 segundos como mucho. La API no crea la base de datos: el servidor y las bases de datos los prepara
  el humano por su cuenta, sin Docker ni scripts del proyecto.
- **HU-18-C13:** si al arrancar ya hay datos guardados que no son válidos (por ejemplo, un contrato con salario 0) o a una tabla
  le falta una columna, la API no arranca, avisa y no modifica la base de datos, igual que en el sprint 06. Cuentan los valores
  guardados, no el tipo con que se declaró la columna: una columna de otro tipo, en una tabla sin filas, no impide arrancar.
- **HU-18-C14:** si al arrancar otro programa tiene bloqueadas las tablas y no deja leerlas, la API espera unos 5 segundos. Si
  el bloqueo termina durante la espera, arranca con normalidad. Si no, no arranca, avisa de que no puede leer los datos, no de
  que estén dañados, y no modifica la base de datos. Si el bloqueo solo impide escribir, arranca. Todo igual que en el sprint 06.
- **HU-18-C15:** cuando la API no arranca, el aviso distingue cinco problemas: falta `DATABASE_URL` o está vacía (C5), no se puede
  conectar (C8), no se pueden crear las tablas (C7), no se pueden leer (C14) o la base de datos está dañada (C13, o C7 si solo hay
  una tabla). Los tres últimos indican el nombre de la base de datos. El de conexión es el mismo para todas las causas: con el
  servidor parado o con la contraseña incorrecta, pide revisar `DATABASE_URL` y que PostgreSQL esté en marcha, sin repetir el
  error original.

Fallos con la API en marcha:
- **HU-18-C9:** si PostgreSQL se para, las peticiones reciben el mismo error 500 que hasta ahora. Cuando vuelve, la API
  funciona sin reiniciarla. Un cambio que falla no deja nada a medias.
- **HU-18-C10:** un nombre con el carácter nulo (`\u0000`) se rechaza con 422, tanto en el alta como en la actualización, y no
  se guarda nada: si actualizo a Ana con el nombre "Ana\u0000López", queda como estaba. Solo se rechaza al guardar: buscar por
  nombre un texto con ese carácter responde como hasta ahora.
- **HU-18-C11:** si otro programa bloquea las tablas, la petición espera unos 5 segundos y después falla con 500.

Seguridad de los tests:
- **HU-18-C12:** los tests usan solo la base de datos de `TEST_DATABASE_URL` y nunca la de `DATABASE_URL`. Si su nombre no
  acaba en `_test` (por ejemplo, "empleados"), la suite se para antes de borrar nada. También se para si falta
  `TEST_DATABASE_URL` o si apunta a la misma base de datos que `DATABASE_URL`. Son la misma si coinciden el servidor, el puerto
  (5432 si no se indica) y el nombre, aunque cambien el usuario o la contraseña; `localhost`, `127.0.0.1` y `::1` son el mismo
  servidor. Solo se comparan las direcciones: el mismo servidor escrito con otros dos nombres distintos no se detecta. Si falta
  `DATABASE_URL`, no hay nada que comparar y la suite sigue.

**Choca con:** nada pendiente: la spec v7.3 ya describe PostgreSQL. Estos eran los choques; el propio humano pidió sustituir o
eliminar estas reglas en `docs/criterios-postgresql.md`:
- **RN-35 a RN-40, P-47 a P-54 y los CA sobre el fichero** (cortado, con 0 bytes, sin permisos, bloqueado, con el disco
  lleno): hablan de SQLite. El `arquitecto` decide uno por uno si se elimina, se sustituye por C7 a C11, C14 o C15, o sigue en vigor
  porque trata de los datos y no del fichero. C13 y C14 ya deciden una parte: los datos no válidos y las tablas que no se pueden
  leer por un bloqueo siguen impidiendo arrancar.
- **P-46 y P-55**, que esa lista no nombra, tratan de lo mismo: cuándo se crea el fichero y qué daños entre filas se detectan.
  También hay menciones a SQLite en RN-15 y en las secciones 1 a 4 y 8 de la spec. El `arquitecto` las revisa igual.
- **RN-04 y la sección 4:** hoy admiten un nombre con el carácter nulo; C10 lo rechaza.
- **HU-17:** sigue `Terminada`, pero sus criterios sobre el fichero dejan de aplicarse donde C1 a C11 o C13 a C15 dicen otra cosa.
- **`AGENTS.md`, "Storage":** no choca. Dice que `storage.crear_tablas()` nunca borra datos y que, al arrancar, solo se usa si no
  existe ninguna de las dos tablas; con una sola, la API no arranca (C7). Llamada directamente, la función crea la tabla que
  falte: lo ha decidido el humano (P-56 y CA-325 de la spec).
- **Enunciado y rúbrica:** ver "Efecto en lo que evalúa la rúbrica".

**Datos ya guardados:** no hay datos antiguos que migrar, según el humano. Se empieza con el directorio vacío, y un
`db/empleados.db` anterior no se importa ni se toca.
**Dudas:** ninguna.

**Confirmado por el humano (2026-12-28):** la prioridad `Alta`; los datos no válidos ya guardados (C13); las tablas bloqueadas al
arrancar, que siguen como hoy (C14); el carácter nulo solo se rechaza al guardar (C10); `DATABASE_URL` vacía en el sistema
(C4 y C5), y cuándo se para la suite (C12). C14 se añadió con el sprint ya aprobado. También ha aclarado que el proyecto no usa Docker ni `scripts/` (C8).

**Nota (revisión de la spec, 2026-12-28):** con el sprint ya aprobado, el humano ha aprobado P-57, P-59, P-61, P-62 y P-63 con los
supuestos del `arquitecto`.
- **Pasan a criterios:** P-57 precisa C13; P-59 es C15 y el fallo al crear las tablas de C7; P-61 precisa C4 y C5, y P-62, C12.
  El texto exacto de los avisos está en P-59.
- **P-63 no añade criterios:** dice cómo se comprueba, no qué hace la API. Los tests simulan que PostgreSQL está parado. La parada
  de verdad (C3 y C9) la comprueba el humano una vez, a mano, durante el paso 7. Está hecha: el resultado, y quién comprobó cada
  parte, está en el cierre de `docs/sprints/sprint-07.md`.

**Fuera de la historia, según el humano:** usuarios y permisos en la API, pool de conexiones, varios procesos, migraciones con
Alembic, copias de seguridad y despliegue en un servidor.

**Aviso para el arquitecto:**
- Las decisiones técnicas del humano (librería, tipos de las columnas, id nuevo, email repetido, conexiones e interfaz de los
  tests) están en `docs/criterios-postgresql.md`.
- **Datos no válidos con la API en marcha:** C13 solo habla del arranque. Hoy solo fallan las peticiones que necesitan esos datos
  (HU-17-C12 y HU-17-C17), y C2 pide responder igual.
- **Dos empleados guardados con el mismo email** no son datos no válidos para C13: la API arranca, como en HU-17-C11.
- **Tablas bloqueadas al arrancar:** ya está decidido por el humano (C14): se mantiene lo de hoy, que está en RN-38, RN-40, P-50,
  P-51 y P-52 de la spec. C11 trata de las peticiones.
- **C6 y C8:** el error original de la conexión puede incluir parte de la dirección. Hay que comprobar que la contraseña no
  sale tampoco en ese detalle, también con una dirección mal escrita.
- **C9:** si la conexión se corta justo al confirmar un cambio, la API puede dar 500 sin saber si se ha guardado. Lo exigible es
  que esté completo o no esté, como en HU-17-C6.
