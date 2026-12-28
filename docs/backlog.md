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
| HU-11 | Consultar un contrato | Media | S | En sprint 05 |
| HU-12 | Corregir un contrato | Media | M | En sprint 05 |
| HU-13 | Anular un contrato | Media | M | En sprint 05 |
| HU-14 | Ver los contratos que terminan entre dos fechas | Media | S | En sprint 05 |
| HU-15 | Buscar empleados por nombre | Media | S | En sprint 05 |
| HU-16 | Ver los contratos solapados | Baja | M | En sprint 05 |

Estados: Pendiente, En sprint NN, Terminada (sprint NN), Descartada.

El orden de la tabla es el orden propuesto. HU-01 a HU-10 son `Alta` porque las pide el enunciado. HU-11 a HU-16
son **ideas del humano** (2026-12-28), que también confirmó su prioridad: ni el enunciado ni la rúbrica las exigen.

## Ajustes pendientes

Cambios que no alteran el comportamiento de la API. No son historias: siguen la norma "Ajuste" de
`AGENTS.md` y se hacen cuando los pida el humano.

Ninguno. Los dos que había (W-2 y `disallow_untyped_defs`) se hicieron durante el sprint 04.

## Pendientes de la spec

Cambios de la spec o de los tests que no alteran el comportamiento de la API. No son historias, porque el
usuario no gana nada nuevo, ni ajustes, porque tocan la spec o los tests. Los lleva a la spec el `arquitecto`.

**Sprint 05, sobre la spec v5.0 (en borrador):** los CA todavía no citan los criterios añadidos el 2026-12-28. En los
cubiertos solo falta la referencia. En los demás, la definición de hecho exige un CA nuevo o ampliar el que hay.

| Criterio | CA que lo cubre | Qué falta |
|----------|-----------------|-----------|
| HU-11-C5 | CA-169 | Solo la referencia |
| HU-11-C6 | Ninguno | **Un CA** |
| HU-11-C7 | CA-169 (0 y negativos), CA-172 | Solo la referencia |
| HU-12-C12 | CA-184 | Solo la referencia |
| HU-12-C13 | CA-191 | Solo la referencia |
| HU-12-C14 | CA-190 | Solo la referencia |
| HU-13-C24 | CA-195, CA-201, CA-203 | Solo la referencia |
| HU-13-C25 | CA-220, CA-221 | **En parte:** que la API no arranca y no modifica el fichero solo se comprueba con "quizás" |
| HU-13-C26 | CA-207, CA-208 | Solo la referencia |
| HU-13-C27 | CA-199 | Solo la referencia |
| HU-13-C28 | CA-200 | Solo la referencia |
| HU-13-C29 | CA-205 | **En parte:** falta el valor no válido al corregir |
| HU-15-C13 | CA-247 | Solo la referencia |
| HU-15-C14 | CA-261 | **En parte:** falta la "ł" |
| HU-15-C15 | Ninguno | **Un CA** |
| HU-15-C16 | Ninguno | **Un CA** |
| HU-15-C17 | CA-252 | Solo la referencia |

De los sprints anteriores no queda nada pendiente: la spec v4.2 lo recogió todo.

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
| Persistencia en `empleados.json`: carga al iniciar | HU-03 |
| Persistencia en `empleados.json`: guarda tras cada cambio | HU-01, HU-06, HU-07, HU-08 |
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

El humano dio el motivo de HU-15 y confirmó el beneficio ("para…") de las demás el 2026-12-28.

**Efecto en lo que evalúa la rúbrica:**
- **Listado de contratos de un empleado (criterio 4):** HU-13 deja de mostrar los anulados. Sin contratos anulados
  responde igual que hasta ahora (HU-13-C8).
- **Datos del contrato (criterio 2):** siguen estando los seis que pide el enunciado. La marca de anulado solo se ve
  en los contratos anulados (HU-13-C14).
- **Listado de empleados (criterio 3):** HU-15 añade un filtro opcional; sin él, responde igual.

## Detalle

Las dudas se numeran `D-xx`. Mientras una historia tenga dudas, no está preparada. Las opciones
recomendadas no están decididas: al resolverlas el humano, pasan a ser criterios. El 2026-12-27 el
humano resolvió D-01 a D-23, y el 2026-12-28, D-24 a D-33, estas diez con la opción recomendada. Todas son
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
**Nota (2026-12-28):** cuando se haga HU-15, el nombre dejará de ser un dato desconocido para C8 y para HU-04.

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
con los contratos incoherentes lo decide P-38 (C30 y C31).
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
**Nota (2026-12-28):** cuando se haga HU-13, C1 no incluirá los contratos anulados, y pedir los anulados dejará de
ser un dato desconocido para C5.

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
**Nota (2026-12-28):** cuando se haga HU-13, el "todos" de C6 no incluirá los contratos anulados, y pedir los
anulados dejará de ser un dato desconocido para C8.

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

**Choca con:** nada en las `RN-xx` ni las `P-xx`. La spec (§2) deja fuera consultar un contrato por su id: el humano
aprobó cambiarlo el 2026-12-28.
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

**Choca con:** nada en las `RN-xx` ni las `P-xx`. La spec (§2) deja fuera modificar contratos: el humano aprobó
cambiarlo el 2026-12-28.
**Datos ya guardados:** solo cambia el contrato indicado; los demás contratos y los empleados quedan igual.
**Dudas:** ninguna. Necesita HU-11 terminada o en el mismo sprint.
**Nota:** C2, C7, C8 y C9 siguen lo que ya se hace al actualizar un empleado (HU-06) y al registrar un contrato (HU-08).
C11 recoge la decisión del humano sobre D-26. Qué pasa si el contrato está anulado o si se envía "anulado" está en
HU-13 (C16 a C19); hasta que se haga HU-13, "anulado" es un dato desconocido para C8.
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

**Choca con:** el humano aprobó estos cambios el 2026-12-28:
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

**Choca con:** **RN-17** y **P-26** (y HU-05-C8), que rechazan cualquier dato distinto de cargo y activo. El humano aprobó
el 2026-12-28 admitir también el nombre. La spec (§2) deja fuera buscar por nombre: también aprobó cambiarlo. Buscar por
email sigue fuera.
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
