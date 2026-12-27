# Sprint 04

**Estado:** Cerrado
**Inicio:** 2026-12-27
**Cierre:** 2026-12-27

## Objetivo

El responsable de personal podrá registrar los contratos de un empleado y consultarlos, todos o solo los
vencidos, sin perderlos al volver a arrancar la API.

## Historias

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-08 | Registrar un contrato de un empleado | M | Terminada |
| HU-09 | Listar los contratos de un empleado | S | Terminada |
| HU-10 | Ver solo los contratos vencidos | S | Terminada |

El detalle y los criterios están en `docs/backlog.md`. El humano aprobó el sprint el 2026-12-27 e incluyó HU-10.
Con las tres historias se completan los criterios 2, 4 y 5 de la rúbrica, y con ellos toda la rúbrica.

**`vencidos` en este sprint:** es un filtro admitido al listar los contratos (HU-10). Solo se rechazan los demás
datos desconocidos, como "tipo", con el filtro o sin él (HU-09-C5, HU-10-C8).

**Orden de tareas recomendado**, para que cada paso deje algo que funcione:

1. **Registrar** (HU-08): incluye cargar, guardar y conservar los contratos.
2. **Listar** (HU-09): todos los contratos de un empleado.
3. **Filtrar** (HU-10): añade `vencidos` al listado ya hecho.

## Pendientes de la spec incluidos

El humano los aceptó el 2026-12-27. Solo cambian referencias, no los criterios ni sus tests:

1. **P-11** cita también CA-95 y CA-102, y **P-15**, también CA-94.
2. **CA-89 a CA-93** citan P-27.
3. **CA-78** cita también HU-06-C15, y **CA-96 y CA-101**, HU-07-C5.

## Avisos para el arquitecto

**RN-07 se sustituye.** El humano lo aprobó el 2026-12-27. Hoy un fichero con contratos se trata como dañado y
la API no arranca. Implica:

- **Regla nueva:** RN-07 no se borra: se marca como sustituida y se crea otra con el siguiente número libre,
  que admite contratos si son válidos. Hay que revisar las reglas y los CA que citan RN-07.
- **Formato anterior:** un CA comprueba que se carga un fichero con empleados y la lista de contratos vacía
  (HU-08-C8). La API ya lo carga, así que su test puede nacer en verde: es lo esperado en el paso 4.
- **Conservar los contratos:** el alta, la actualización y la baja de empleados deben mantener los contratos
  ya guardados. Hoy guardan siempre la lista vacía, así que los borrarían. Conviene un CA para cada una.
- **Por decidir en la spec:** qué hacer si el fichero trae un contrato de un empleado que no existe o un
  id_contrato repetido. Recomendado: tratarlo como dañado, como un id de empleado repetido (RN-11).

**Reglas que hoy solo hablan de empleados** y hay que ampliar a los contratos. No hay contradicción:

- **Datos desconocidos:** P-04 y RN-05 al registrar (se ignoran, HU-08-C20); P-26 y RN-17 al listar, con
  filtro o sin él (se rechaza, HU-09-C5 y HU-10-C8). P-26 dice que solo afecta al listado de empleados.
- **Filtro `vencidos`:** P-23 si está vacío (se rechaza), P-24 si se repite (cuenta el último valor) y P-25 para
  las formas equivalentes de los booleanos, como "1" y "0". Las tres hablan hoy de `cargo` y `activo`.
- **Guardado y rechazos:** RN-06, RN-08 y RN-13. Si el guardado falla, el contrato no queda registrado.
- **Datos que no se pueden leer o enviar:** RN-12, RN-14 y RN-15.
- **Id del empleado no válido:** P-05, P-12 y P-21.

**Respuestas que ve el usuario y los criterios no fijan.** Se anotan como `P-xx`, con esta recomendación, y el
humano decide al aprobar la spec:

- **Varios errores a la vez al registrar:** avisar solo del primero, en este orden: datos no válidos, empleado que
  no existe y empleado de baja, como en HU-06-C12.
- **Contrato indefinido sin fecha de fin:** la fecha de fin aparece igualmente en los datos, sin valor.
- **Varios errores a la vez al listar:** avisar primero de los datos de la consulta no válidos y después del
  empleado que no existe, el mismo orden que al registrar.
- **Qué fecha es "hoy"** (HU-10-C4): la fecha local del equipo donde se ejecuta la API, tomada en cada consulta,
  no al arrancar.

**Tests de "hoy"** (HU-10-C1 y C4): el resultado depende de la fecha del sistema. La spec debe decir cómo se
prueba sin depender del día en que se ejecuten los tests, incluidos los casos de ayer y de hoy.

Si el humano decide una `P-xx` con un comportamiento que ninguna historia recoge, aunque solo concrete una
respuesta que ve el usuario, el `product-owner` la añade al backlog en ese momento, sin esperar al cierre
(norma ampliada de `AGENTS.md`).

**Empleado de baja:** no admite contratos nuevos (HU-08-C15), pero sus contratos se siguen consultando, con
filtro o sin él: por el empleado, HU-09 y HU-10 solo rechazan al que no existe. Conviene un CA.

## Fuera del sprint

- Filtrar los contratos por otros datos, como el tipo: el enunciado solo pide `vencidos`.
- Modificar o borrar contratos, y consultar uno solo por su id: el enunciado no lo pide.
- Los "Ajustes pendientes" de `docs/backlog.md` (W-2 y `disallow_untyped_defs`): el humano no los ha pedido.

## Tareas

### S4-T01 — Cargar, guardar y conservar los contratos

- **Qué:** añadir el modelo `Contrato` y su enum de tipo, y hacer que el fichero admita contratos válidos (RN-20) y
  que el alta, la actualización y la baja de empleados los conserven.
- **Ficheros:** modifica `app/models.py` y `app/storage.py`
- **Criterios:** CA-133, CA-134, CA-135, CA-136, CA-137, CA-138, CA-139, CA-166
- **Hecho cuando:** pasan los tests de esos CA y los de los sprints anteriores.

### S4-T02 — Registrar un contrato

- **Qué:** añadir `POST /empleados/{id}/contratos`, que valida los datos, da 404 si el empleado no existe y 409 si
  está de baja, asigna el `id_contrato` y guarda el contrato sin dejar rastro si el guardado falla.
- **Ficheros:** crea `app/routers/contratos.py`; modifica `app/models.py`, `app/storage.py` y `app/main.py`
- **Criterios:** CA-105 a CA-132, CA-162, CA-163, CA-164
- **Hecho cuando:** pasan los tests de esos CA y los de S4-T01.

### S4-T03 — Listar los contratos de un empleado

- **Qué:** añadir `GET /empleados/{id}/contratos`, ordenado por `id_contrato`, que rechaza cualquier parámetro de la
  consulta (`vencidos` se admite en S4-T04).
- **Ficheros:** modifica `app/models.py`, `app/storage.py` y `app/routers/contratos.py`
- **Criterios:** CA-140, CA-141, CA-142, CA-143, CA-144, CA-145, CA-146, CA-167 (la carga sin `fecha_fin` se hace en
  S4-T01, pero este CA la comprueba con el listado)
- **Hecho cuando:** pasan los tests de esos CA y los de S4-T02.

### S4-T04 — Filtrar los contratos vencidos

- **Qué:** añadir `storage.hoy()` y el filtro opcional `vencidos` al listado de contratos.
- **Ficheros:** modifica `app/models.py`, `app/storage.py` y `app/routers/contratos.py`
- **Criterios:** CA-147 a CA-161, CA-165
- **Hecho cuando:** pasan los tests de esos CA y la suite completa está en verde.

### S4-T05 — Referencias corregidas, sin trabajo en `app/`

- **Qué:** comprobar que siguen en verde, sin cambiarlos, los tests de los CA en los que solo cambia la
  referencia: los pendientes de la spec y los que citaban RN-07.
- **Ficheros:** ninguno
- **Criterios:** CA-11, CA-33, CA-34, CA-37, CA-38, CA-41, CA-78, CA-79, CA-89, CA-90, CA-91, CA-92, CA-93, CA-96,
  CA-98, CA-101
- **Hecho cuando:** pasan los tests de esos CA sin haberlos modificado.

**Excepción a la fase roja:** CA-136 a CA-139 y CA-166 nacen **en verde**. La API ya carga el formato anterior
(CA-136) y hoy trata como dañado cualquier fichero con contratos: no arranca y no lo modifica (CA-137 a CA-139 y
CA-166). Estos cuatro protegen S4-T01: deben seguir en verde cuando el fichero admita contratos. Los demás CA Nuevos
deben empezar en rojo.

### Cobertura

| CA | Cambio | Historia | Tarea |
|----|--------|----------|-------|
| CA-11 | Modificado (solo la referencia) | HU-01-C6 | S4-T05 |
| CA-33 | Modificado (solo la referencia) | HU-03-C4 | S4-T05 |
| CA-34 | Modificado (solo la referencia) | HU-03-C4 | S4-T05 |
| CA-37 | Modificado (solo la referencia) | HU-03-C1 | S4-T05 |
| CA-38 | Modificado (solo la referencia) | HU-03-C1 | S4-T05 |
| CA-41 | Modificado (solo la referencia) | HU-03-C4 | S4-T05 |
| CA-78 | Modificado (solo la referencia) | HU-06-C1, HU-06-C6, HU-06-C15 | S4-T05 |
| CA-79 | Modificado (solo la referencia) | HU-06-C4 | S4-T05 |
| CA-89 | Modificado (solo la referencia) | HU-06-C6 | S4-T05 |
| CA-90 | Modificado (solo la referencia) | HU-06-C1 | S4-T05 |
| CA-91 | Modificado (solo la referencia) | HU-06-C9 | S4-T05 |
| CA-92 | Modificado (solo la referencia) | HU-06-C10 | S4-T05 |
| CA-93 | Modificado (solo la referencia) | HU-06-C11 | S4-T05 |
| CA-96 | Modificado (solo la referencia) | HU-07-C1, HU-07-C5 | S4-T05 |
| CA-98 | Modificado (solo la referencia) | HU-07-C3 | S4-T05 |
| CA-101 | Modificado (solo la referencia) | HU-07-C4, HU-07-C5 | S4-T05 |
| CA-105 | Nuevo | HU-08-C1 | S4-T02 |
| CA-106 | Nuevo | HU-08-C2 | S4-T02 |
| CA-107 | Nuevo | HU-08-C7 | S4-T02 |
| CA-108 | Nuevo | HU-08-C7 | S4-T02 |
| CA-109 | Nuevo | HU-08-C3, HU-08-C9, HU-08-C16 | S4-T02 |
| CA-110 | Nuevo | HU-08-C9 | S4-T02 |
| CA-111 | Nuevo | HU-08-C4, HU-08-C21 | S4-T02 |
| CA-112 | Nuevo | HU-08-C15, HU-08-C21 | S4-T02 |
| CA-113 | Nuevo | HU-08-C4, HU-08-C5, HU-08-C15, HU-08-C22 | S4-T02 |
| CA-114 | Nuevo | HU-08-C5, HU-08-C17 | S4-T02 |
| CA-115 | Nuevo | HU-08-C6 | S4-T02 |
| CA-116 | Nuevo | HU-08-C6 | S4-T02 |
| CA-117 | Nuevo | HU-08-C6, HU-08-C26 | S4-T02 |
| CA-118 | Nuevo | HU-08-C10, HU-08-C25 | S4-T02 |
| CA-119 | Nuevo | HU-08-C11, HU-08-C24, HU-08-C25 | S4-T02 |
| CA-120 | Nuevo | HU-08-C11 | S4-T02 |
| CA-121 | Nuevo | HU-08-C12 | S4-T02 |
| CA-122 | Nuevo | HU-08-C13 | S4-T02 |
| CA-123 | Nuevo | HU-08-C14 | S4-T02 |
| CA-124 | Nuevo | HU-08-C14, HU-08-C27 | S4-T02 |
| CA-125 | Nuevo | HU-08-C6, HU-08-C27 | S4-T02 |
| CA-126 | Nuevo | HU-08-C1, HU-08-C28 | S4-T02 |
| CA-127 | Nuevo | HU-08-C18 | S4-T02 |
| CA-128 | Nuevo | HU-08-C19 | S4-T02 |
| CA-129 | Nuevo | HU-08-C20 | S4-T02 |
| CA-130 | Nuevo | HU-08-C5, HU-08-C6 | S4-T02 |
| CA-131 | Nuevo | HU-08-C7 | S4-T02 |
| CA-132 | Nuevo | HU-08-C4 | S4-T02 |
| CA-133 | Nuevo | HU-08-C7 | S4-T01 |
| CA-134 | Nuevo | HU-08-C7 | S4-T01 |
| CA-135 | Nuevo | HU-08-C7, HU-08-C31 | S4-T01 |
| CA-136 | Nuevo (nace en verde) | HU-08-C8 | S4-T01 |
| CA-137 | Nuevo (nace en verde) | HU-08-C4, HU-08-C30 | S4-T01 |
| CA-138 | Nuevo (nace en verde) | HU-08-C9, HU-08-C30 | S4-T01 |
| CA-139 | Nuevo (nace en verde) | HU-08-C6, HU-08-C10, HU-08-C12, HU-08-C14, HU-08-C30 | S4-T01 |
| CA-140 | Nuevo | HU-09-C1 | S4-T03 |
| CA-141 | Nuevo | HU-08-C8, HU-09-C2 | S4-T03 |
| CA-142 | Nuevo | HU-09-C3, HU-09-C6 | S4-T03 |
| CA-143 | Nuevo | HU-09-C4 | S4-T03 |
| CA-144 | Nuevo | HU-09-C5 | S4-T03 |
| CA-145 | Nuevo | HU-09-C3, HU-09-C5, HU-09-C6 | S4-T03 |
| CA-146 | Nuevo | HU-08-C31, HU-09-C1 | S4-T03 |
| CA-147 | Nuevo | HU-10-C1 | S4-T04 |
| CA-148 | Nuevo | HU-10-C2 | S4-T04 |
| CA-149 | Nuevo | HU-10-C3 | S4-T04 |
| CA-150 | Nuevo | HU-10-C4 | S4-T04 |
| CA-151 | Nuevo | HU-10-C4, HU-10-C11 | S4-T04 |
| CA-152 | Nuevo | HU-10-C4, HU-10-C11 | S4-T04 |
| CA-153 | Nuevo | HU-10-C5 | S4-T04 |
| CA-154 | Nuevo | HU-10-C6 | S4-T04 |
| CA-155 | Nuevo | HU-10-C6 | S4-T04 |
| CA-156 | Nuevo | HU-10-C7 | S4-T04 |
| CA-157 | Nuevo | HU-10-C8 | S4-T04 |
| CA-158 | Nuevo | HU-10-C9, HU-10-C12 | S4-T04 |
| CA-159 | Nuevo | HU-10-C6, HU-10-C13 | S4-T04 |
| CA-160 | Nuevo | HU-10-C1, HU-10-C6, HU-10-C14 | S4-T04 |
| CA-161 | Nuevo | HU-10-C1 | S4-T04 |
| CA-162 | Nuevo | HU-08-C23 | S4-T02 |
| CA-163 | Nuevo | HU-08-C23 | S4-T02 |
| CA-164 | Nuevo | HU-08-C29 | S4-T02 |
| CA-165 | Nuevo | HU-10-C10 | S4-T04 |
| CA-166 | Nuevo (nace en verde) | HU-08-C30 | S4-T01 |
| CA-167 | Nuevo | HU-08-C24, HU-08-C25, HU-08-C30 | S4-T03 |

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:** HU-08, HU-09 y HU-10. Objetivo cumplido. También están resueltos los tres pendientes
  de la spec. Es el último sprint: no queda ninguna historia pendiente en el backlog.
- **Vuelven al backlog, y por qué:** ninguna.
- **Ajustes hechos, y desfase con "Fuera del sprint":** esa sección dice que el humano no ha pedido los "Ajustes
  pendientes". Era cierto al planificar, pero los pidió después, durante el sprint, y están hechos en el commit
  `dd49cad`: los `Raises` de `guardar` y `crear_empleado` (W-2) y `disallow_untyped_defs` en `mypy.ini`. La sección
  se deja como se aprobó y el cambio queda anotado aquí (hallazgo I1 del `criticator`).
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
  - **Tests y mypy:** 228 tests en verde (96 nuevos y 132 anteriores) y `mypy app` sin errores, según el
    `qa-tester`.
  - **`qa-tester` (spec v4.2):** OK con avisos, 0 KO y sin regresiones: en OK los 63 CA nuevos (CA-105 a CA-167) y
    los 16 modificados solo en la referencia. Dos WARNING de estilo, que se dejan como están:
    - Variables locales sin anotación de tipo en `app/storage.py` y `app/models.py`, como en sprints anteriores. La
      norma no aclara si las incluye.
    - Líneas de más de 79 caracteres en los tests. El límite solo obliga a `app/`.
  - **`criticator` (`final`):** APTO, sin BLOQUEANTES ni riesgos de rúbrica. `README.md` coincide con la spec y el
    código. Dio dos detalles:
    - **I1:** el desfase anotado arriba.
    - **S1:** `mypy.ini` no figuraba en las zonas de escritura de `AGENTS.md`. El humano lo ha añadido a la fila del
      `desarrollador` durante el cierre.
  - **Rúbrica:** completos los cinco criterios, y cubierto todo el enunciado.
- **Deuda técnica:** ninguna en el backlog. No se ha probado con Python 3.13 (solo con 3.14.4) ni en Windows.
- **Qué ha funcionado:** (propuestas; las revisa el humano)
  - Llevar al backlog P-31 a P-39 antes de la revisión del plan: destapó tres criterios sin CA.
  - Revisar el plan antes de aprobar la spec: el `criticator` encontró una contradicción entre RN-20 y P-38.
  - Ningún KO ni vuelta atrás en los pasos 7 y 8.
- **Qué cambiar en el próximo sprint:** (propuesta; el humano decide si pasa a `AGENTS.md`)
  - Si el humano pide un ajuste con un sprint abierto, anotarlo en ese momento en el fichero del sprint, y si crea
    un fichero nuevo, darle dueño en las zonas de escritura. Habría evitado I1 y S1.
