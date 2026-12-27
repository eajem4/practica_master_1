# Sprint 02

**Estado:** Cerrado
**Inicio:** 2026-12-27
**Cierre:** 2026-12-27

## Objetivo

El responsable de personal podrá ver el listado de empleados y filtrarlo por cargo, por activo o por
los dos a la vez.

## Historias

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-04 | Listar los empleados | S | Terminada |
| HU-05 | Filtrar el listado de empleados | S | Terminada |

El detalle y los criterios están en `docs/backlog.md`.

**Nota sobre HU-04-C3, HU-05-C2 y HU-05-C5** (empleados de baja): en este sprint todavía no se puede
dar de baja a nadie, porque HU-07 no entra. Para comprobarlos hay que partir de datos ya guardados con
un empleado inactivo.

**Decisiones del humano al aprobar el sprint** (2026-12-27):

- **Valor de "activo" no válido** (por ejemplo, "quizás"): la consulta se rechaza, igual que con un cargo
  no permitido (HU-05-C6).
- **Orden del listado:** por id, de menor a mayor, sin filtros (HU-04-C4) y con ellos (HU-05-C7). Para
  comprobarlo hay que partir de datos ya guardados en otro orden, porque las altas ya van de menor a mayor.

## Fuera del sprint

- Actualizar y dar de baja empleados (HU-06 y HU-07).
- Todo lo relacionado con contratos (HU-08, HU-09 y HU-10). HU-08 necesita antes que el humano apruebe
  cambiar RN-07.
- Buscar por nombre o email, elegir el orden y repartir el listado en páginas: no lo pide el enunciado.
- Los "Ajustes pendientes" de `docs/backlog.md`: el humano no los ha pedido.

## Tareas

### S2-T01 — Listado de empleados

- **Qué:** añadir `GET /empleados`, que devuelve a todos los empleados, activos y de baja, ordenados por id.
- **Ficheros:** modifica `app/storage.py` y `app/routers/empleados.py`
- **Criterios:** CA-62, CA-63, CA-64, CA-65
- **Hecho cuando:** pasan los tests de esos CA y los del sprint 1.

### S2-T02 — Filtros por cargo y por activo

- **Qué:** añadir al listado los filtros opcionales `cargo` y `activo`, que se pueden combinar, y rechazar con
  422 los valores no válidos y los parámetros desconocidos.
- **Ficheros:** modifica `app/storage.py`, `app/routers/empleados.py` y, si hace falta, `app/models.py`
- **Criterios:** CA-66, CA-67, CA-68, CA-69, CA-70, CA-71, CA-72, CA-73, CA-74, CA-75
- **Hecho cuando:** pasan los tests de esos CA y la suite completa está en verde.

### Cobertura

| CA | Cambio | Historia | Tarea |
|----|--------|----------|-------|
| CA-62 | Nuevo | HU-04-C1 | S2-T01 |
| CA-63 | Nuevo | HU-04-C2 | S2-T01 |
| CA-64 | Nuevo | HU-04-C3 | S2-T01 |
| CA-65 | Nuevo | HU-04-C4 | S2-T01 |
| CA-66 | Nuevo | HU-05-C1 | S2-T02 |
| CA-67 | Nuevo | HU-05-C2 | S2-T02 |
| CA-68 | Nuevo | HU-05-C2 | S2-T02 |
| CA-69 | Nuevo | HU-05-C3 | S2-T02 |
| CA-70 | Nuevo | HU-05-C4 | S2-T02 |
| CA-71 | Nuevo | HU-05-C5 | S2-T02 |
| CA-72 | Nuevo | HU-05-C6 | S2-T02 |
| CA-73 | Nuevo | HU-05-C7 | S2-T02 |
| CA-74 | Nuevo | HU-05-C4, HU-05-C6 | S2-T02 |
| CA-75 | Nuevo | HU-05 (P-26) | S2-T02 |

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:** HU-04 y HU-05. Objetivo cumplido.
- **Vuelven al backlog, y por qué:** ninguna.
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
  - **Tests y mypy:** 91 casos en verde (16 nuevos y 75 del sprint 1) y `mypy app` sin errores, según el
    `qa-tester`.
  - **`qa-tester` (única auditoría, spec v2.1):** OK: 14 CA OK (CA-62 a CA-75), 0 KO y 0 WARNING. Sin
    regresión, sin cambios en los tests anteriores y con `db/empleados.json` intacto. Comprobó a mano P-24 y
    P-25, que no tienen test.
  - **`criticator` (`final`):** APTO, sin BLOQUEANTES ni riesgos de rúbrica. Dio una incoherencia (I1) y una
    sugerencia (S1), y el humano aceptó las dos recomendaciones:
    - **I1:** el backlog no recogía el rechazo de datos desconocidos en la consulta (P-26, CA-75). Se ha
      añadido HU-05-C8 y corregido HU-04. Falta que CA-75 cite HU-05-C8.
    - **S1:** P-24 y P-25 no tienen CA ni test. Queda anotado para el sprint 03.
  - **Rúbrica:** cubierto el criterio 1. Del 3 faltan `PUT` (HU-06) y `DELETE` (HU-07); del 5, la prueba del
    registro de contrato (HU-08). El 2 y el 4 están pendientes (HU-08 a HU-10).
- **Deuda técnica:** los tres "Pendientes de la spec" de `docs/backlog.md` (referencia de CA-75, y CA y test
  para P-24 y P-25) y los dos "Ajustes pendientes" del sprint 01, sin cambios (W-2 y
  `disallow_untyped_defs`). Además, el humano aún tiene que aprobar el cambio de RN-07 que necesita HU-08.
- **Qué ha funcionado:** (propuestas; las revisa el humano)
  - Probar en una app mínima lo que la spec afirma sobre FastAPI antes de aprobarla.
  - Decidir las dudas y aplicar las correcciones del `criticator` en un solo cambio de la spec.
  - La norma "KO o WARNING". Ha bastado una auditoría, sin KO, frente a las tres del sprint 01.
- **Qué cambiar en el próximo sprint:** (propuesta; el humano decide si pasa a `AGENTS.md`)
  - Cuando el humano decida una `P-xx` con un comportamiento que ninguna historia recoge, llevarlo también al
    backlog en ese momento, y no al cerrar.
