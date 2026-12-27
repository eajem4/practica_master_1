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
| HU-08 | Registrar un contrato de un empleado | Alta | M | En sprint 04 |
| HU-09 | Listar los contratos de un empleado | Alta | S | En sprint 04 |
| HU-10 | Ver solo los contratos vencidos | Alta | S | En sprint 04 |

Estados: Pendiente, En sprint NN, Terminada (sprint NN), Descartada.

El orden de la tabla es el orden propuesto. Todas son `Alta` porque todas las pide el enunciado.

## Ajustes pendientes

Cambios que no alteran el comportamiento de la API. No son historias: siguen la norma "Ajuste" de
`AGENTS.md` y se hacen cuando los pida el humano.

- **Documentar un error de guardado** (aviso W-2 del `qa-tester`, sprint 01): los `Raises` de `guardar`
  y `crear_empleado`, en `app/storage.py`, no mencionan el `ValueError` del caso P-22 de la spec.
- **Avisar de las funciones sin tipos** (sprint 01): activar `disallow_untyped_defs` en la
  configuración de mypy, porque hoy `mypy app` no avisa de ellas. En el sprint 03 volvió a pasar: el
  `refactorizador` encontró 9 errores que `mypy app` no mostraba y `--strict` sí.

## Pendientes de la spec

Cambios de la spec o de los tests que no alteran el comportamiento de la API. No son historias, porque el
usuario no gana nada nuevo, ni ajustes, porque tocan la spec o los tests. Los lleva a la spec el `arquitecto`.

El humano aceptó estos el 2026-12-27, al cerrar el sprint 03, para que se corrijan en el sprint 04 (hallazgo
I2 del `criticator`). Solo cambian referencias, no los criterios ni sus tests:

- **P-11** debe citar también CA-95 y CA-102, y **P-15**, también CA-94.
- **CA-89 a CA-93** deben citar P-27.
- **CA-78** debe citar también HU-06-C15, y **CA-96 y CA-101**, HU-07-C5.

El 2026-12-27, durante el sprint 04, el humano aceptó P-31 a P-39 como están escritas en la spec v4.0. Lo que
ninguna historia recogía se añadió como criterios nuevos. Los CA de la tabla deben citarlos:

| Criterio nuevo | Origen | CA que lo cubre |
|----------------|--------|-----------------|
| HU-08-C21 | P-31 | CA-111, CA-112 |
| HU-08-C22 | P-32 | CA-113 |
| HU-08-C23 | P-32, RN-22 | **Ninguno**: ningún CA envía varios datos no válidos ni el tipo no válido sin fecha de fin |
| HU-08-C24 | P-33 | CA-119 |
| HU-08-C25 | P-33 | CA-118, CA-119 |
| HU-08-C26 | P-34 | CA-117 |
| HU-08-C27 | P-35 | CA-124, CA-125 |
| HU-08-C28 | P-35 | CA-126 |
| HU-08-C29 | P-35 | **Ninguno** |
| HU-08-C30 | P-38 | CA-137, CA-138, CA-139. En parte: no comprueban que el fichero quede intacto |
| HU-08-C31 | P-38 | CA-135, CA-146 |
| HU-09-C6 | P-36 | CA-145 |
| HU-10-C10 | P-36 | **Ninguno**: CA-145 solo prueba un dato desconocido, no el filtro no válido |
| HU-10-C11 | P-37 | CA-151, CA-152 |
| HU-10-C12 | P-39 | CA-158 (caso vacío) |
| HU-10-C13 | P-39 | CA-159 |
| HU-10-C14 | P-39 | CA-160 |

Cada criterio necesita al menos un CA, así que faltan los de HU-08-C23, HU-08-C29 y HU-10-C10.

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

## Detalle

Las dudas se numeran `D-xx`. Mientras una historia tenga dudas, no está preparada. Las opciones
recomendadas no están decididas: al resolverlas el humano, pasan a ser criterios. El 2026-12-27 el
humano resolvió D-01 a D-23, que ya son criterios. No queda ninguna abierta.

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
