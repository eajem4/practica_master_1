# Sprint 02

**Estado:** Aprobado
**Inicio:** 2026-12-27
**Cierre:** —

## Objetivo

El responsable de personal podrá ver el listado de empleados y filtrarlo por cargo, por activo o por
los dos a la vez.

## Historias

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-04 | Listar los empleados | S | — |
| HU-05 | Filtrar el listado de empleados | S | — |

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
- **Historias terminadas:**
- **Vuelven al backlog, y por qué:**
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
- **Deuda técnica:**
- **Qué ha funcionado:**
- **Qué cambiar en el próximo sprint:**
