# Sprint 03

**Estado:** Cerrado
**Inicio:** 2026-12-27
**Cierre:** 2026-12-27

## Objetivo

El responsable de personal podrá actualizar los datos de un empleado y darlo de baja sin perder su
historial.

## Historias

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-06 | Actualizar un empleado | M | Terminada |
| HU-07 | Dar de baja a un empleado | S | Terminada |

El detalle y los criterios están en `docs/backlog.md`. Con ellas se completa el criterio 3 de la rúbrica.

**Decidido al aprobar el sprint (2026-12-27):** si la actualización incluye un dato desconocido, no se rechaza:
se ignora, como en el alta (D-19, recogida en HU-06-C11). P-04 solo habla del alta, así que la spec debe
recogerlo también para la actualización.

## Pendientes de la spec incluidos

El humano los aceptó el 2026-12-27. No son historias ni cambian el comportamiento de la API; el `arquitecto`
los lleva a la spec junto con las historias:

1. **CA-75** cita HU-05-C8, en lugar de solo HU-05. No cambian ni el criterio ni su test.
2. **P-24** (filtro repetido: vale el último valor): un CA nuevo, con su test, para HU-05-C9.
3. **P-25** (formas equivalentes de `activo`, como `1` y `0`): un CA nuevo, con su test, para HU-05-C10.

**Excepción a la fase roja:** la API ya cumple P-24 y P-25, así que sus tests deberían nacer **en verde**. En
el paso 4 es lo esperado para esos dos CA; los de HU-06 y HU-07 sí deben empezar en rojo. Si alguno de los
de P-24 o P-25 falla, el `tester` para y avisa al humano: no es trabajo para el `desarrollador`.

## Avisos para el arquitecto

No hay ninguna contradicción con las RN y P de la spec v2.1, pero varias solo hablan del alta y hay que
ampliarlas:

- **Actualización:** el email y el nombre se normalizan y se validan como en el alta (RN-02, RN-04 y
  RN-12 a RN-15), pero al buscar emails repetidos no cuenta el propio empleado (HU-06-C6).
- **Guardado:** RN-08 y RN-13 valen también para la actualización y la baja: si el guardado falla, el empleado
  queda como estaba, en el fichero y al consultarlo.
- **Baja:** solo cambia "activo". Un email o un nombre sin normalizar que venga del fichero se conserva
  tal cual (HU-07-C1, P-08).
- **Texto que deja de ser cierto:** la sección 7 dice que cargar el fichero es la única forma de tener
  empleados de baja, y la 2 deja fuera HU-06 y HU-07.

## Fuera del sprint

- Todo lo relacionado con contratos (HU-08, HU-09 y HU-10). HU-08 necesita antes que el humano apruebe
  cambiar RN-07.
- Borrar empleados de forma definitiva: el enunciado pide una baja lógica.
- Cambiar solo algunos datos sin enviar los demás: HU-06-C8 exige enviarlos todos.
- Los "Ajustes pendientes" de `docs/backlog.md` (W-2 y `disallow_untyped_defs`): el humano no los ha pedido.

## Tareas

### S3-T01 — Actualizar los datos de un empleado

- **Qué:** añadir `PUT /empleados/{id}`, que valida y normaliza los cuatro datos obligatorios, da 404 si el
  empleado no existe y guarda el cambio sin tocar nada si el guardado falla.
- **Ficheros:** modifica `app/models.py`, `app/storage.py` y `app/routers/empleados.py`
- **Criterios:** CA-78, CA-79, CA-80, CA-81, CA-82, CA-83, CA-84, CA-85, CA-87, CA-90, CA-91, CA-92, CA-93,
  CA-94, CA-95
- **Hecho cuando:** pasan los tests de esos CA y los de los sprints anteriores.

### S3-T02 — Email repetido al actualizar

- **Qué:** rechazar con 409 el email que ya tiene otro empleado, activo o de baja, sin contar el propio y
  después de comprobar que el empleado existe.
- **Ficheros:** modifica `app/storage.py` y `app/routers/empleados.py`
- **Criterios:** CA-86, CA-88, CA-89, CA-104
- **Hecho cuando:** pasan los tests de esos CA y los de S3-T01.

### S3-T03 — Dar de baja a un empleado

- **Qué:** añadir `DELETE /empleados/{id}`, que solo cambia `activo` a `false`, sin normalizar los demás datos.
- **Ficheros:** modifica `app/storage.py` y `app/routers/empleados.py`
- **Criterios:** CA-96, CA-97, CA-98, CA-99, CA-100, CA-101, CA-102, CA-103
- **Hecho cuando:** pasan los tests de esos CA y la suite completa está en verde.

### S3-T04 — Pendientes de HU-05, sin trabajo en `app/`

- **Qué:** comprobar que siguen en verde los tests de los tres pendientes de la spec. La API ya los cumple: los
  de CA-76 y CA-77 nacen en verde y el de CA-75 no cambia. Si alguno falla, se para y se avisa al humano.
- **Ficheros:** ninguno
- **Criterios:** CA-75, CA-76, CA-77
- **Hecho cuando:** pasan los tests de esos CA sin haber cambiado `app/` por ellos.

### Cobertura

| CA | Cambio | Historia | Tarea |
|----|--------|----------|-------|
| CA-75 | Modificado (solo la referencia) | HU-05-C8 | S3-T04 |
| CA-76 | Nuevo (nace en verde) | HU-05-C9 | S3-T04 |
| CA-77 | Nuevo (nace en verde) | HU-05-C10 | S3-T04 |
| CA-78 | Nuevo | HU-06-C1, HU-06-C6 | S3-T01 |
| CA-79 | Nuevo | HU-06-C4 | S3-T01 |
| CA-80 | Nuevo | HU-06-C4 | S3-T01 |
| CA-81 | Nuevo | HU-06-C2 | S3-T01 |
| CA-82 | Nuevo | HU-06-C7 | S3-T01 |
| CA-83 | Nuevo | HU-06-C8 | S3-T01 |
| CA-84 | Nuevo | HU-06-C8, HU-06-C9, HU-06-C13 | S3-T01 |
| CA-85 | Nuevo | HU-06-C3 | S3-T01 |
| CA-86 | Nuevo | HU-06-C3, HU-06-C12 | S3-T02 |
| CA-87 | Nuevo | HU-06-C3, HU-06-C8, HU-06-C12 | S3-T01 |
| CA-88 | Nuevo | HU-06-C5 | S3-T02 |
| CA-89 | Nuevo | HU-06-C6 | S3-T02 |
| CA-90 | Nuevo | HU-06-C1 | S3-T01 |
| CA-91 | Nuevo | HU-06-C9 | S3-T01 |
| CA-92 | Nuevo | HU-06-C10 | S3-T01 |
| CA-93 | Nuevo | HU-06-C11 | S3-T01 |
| CA-94 | Nuevo | HU-06-C4 | S3-T01 |
| CA-95 | Nuevo | HU-06-C4 | S3-T01 |
| CA-96 | Nuevo | HU-07-C1 | S3-T03 |
| CA-97 | Nuevo | HU-07-C1 | S3-T03 |
| CA-98 | Nuevo | HU-07-C3 | S3-T03 |
| CA-99 | Nuevo | HU-07-C3 | S3-T03 |
| CA-100 | Nuevo | HU-07-C2 | S3-T03 |
| CA-101 | Nuevo | HU-07-C4 | S3-T03 |
| CA-102 | Nuevo | HU-07-C3 | S3-T03 |
| CA-103 | Nuevo | HU-07-C2 | S3-T03 |
| CA-104 | Nuevo | HU-06-C14 | S3-T02 |

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:** HU-06 y HU-07. Objetivo cumplido. También están resueltos los tres pendientes de
  la spec, de HU-05.
- **Vuelven al backlog, y por qué:** ninguna.
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
  - **Tests y mypy:** 132 casos en verde (41 nuevos y 91 anteriores) y `mypy app` sin errores, según el
    `qa-tester`.
  - **`qa-tester` (única auditoría, spec v3.1):** OK: 30 CA OK (CA-75 a CA-104), 0 KO y 0 WARNING nuevos. Sin
    regresión, sin cambios en los tests anteriores y con `db/empleados.json` intacto. Comprobó a mano que
    actualizar con un email que otro empleado tiene en mayúsculas en el fichero se rechaza (409). No tiene test
    propio en la actualización; el `criticator` ve suficiente CA-36, porque el alta comparte la comprobación.
  - **`criticator` (`final`):** APTO, sin BLOQUEANTES ni riesgos de rúbrica. Dio dos incoherencias (I1 e I2) y
    dos sugerencias (S1 y S2), y el humano aceptó las cuatro:
    - **I1:** el backlog no recogía la respuesta de la actualización y de la baja (P-27). Se han añadido
      HU-06-C15 y HU-07-C5, que ya comprueban CA-78, CA-96 y CA-101.
    - **I2:** faltan referencias en la spec. Quedan en "Pendientes de la spec" para el sprint 04.
    - **S1:** `README.md` avisa ahora de que no se use `--workers`. Corregido por encargo del humano.
    - **S2:** se han quitado de "Pendientes de la spec" los tres puntos ya hechos.
  - **Rúbrica:** completos los criterios 1 y 3. Del 5 falta la prueba del registro de contrato (HU-08). El 2 y
    el 4 están pendientes (HU-08 a HU-10).
- **Deuda técnica:** las referencias de I2, en "Pendientes de la spec" de `docs/backlog.md`, y los dos "Ajustes
  pendientes" del sprint 01, sin cambios (W-2 y `disallow_untyped_defs`).
- **Qué ha funcionado:** (propuestas; las revisa el humano)
  - Probar en una copia temporal la spec y los tests con implementaciones correctas e incorrectas.
  - Llevar al backlog las decisiones del humano en el momento (P-28 a P-30).
  - Comparar las respuestas de la API antes y después del refactor.
  - Segundo sprint seguido con una sola auditoría y sin KO.
- **Qué cambiar en el próximo sprint:** (propuesta; el humano decide si pasa a `AGENTS.md`)
  - Llevar las `P-xx` al backlog también cuando solo concretan una respuesta visible para el usuario, como P-27.
    Su omisión ha dado un hallazgo en dos sprints seguidos.
