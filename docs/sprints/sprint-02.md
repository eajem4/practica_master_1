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

<!-- La rellena el arquitecto -->

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:**
- **Vuelven al backlog, y por qué:**
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
- **Deuda técnica:**
- **Qué ha funcionado:**
- **Qué cambiar en el próximo sprint:**
