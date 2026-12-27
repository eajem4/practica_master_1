# Sprint 03

**Estado:** Aprobado
**Inicio:** 2026-12-27
**Cierre:** —

## Objetivo

El responsable de personal podrá actualizar los datos de un empleado y darlo de baja sin perder su
historial.

## Historias

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-06 | Actualizar un empleado | M | — |
| HU-07 | Dar de baja a un empleado | S | — |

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

<!-- La rellena el arquitecto -->

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:**
- **Vuelven al backlog, y por qué:**
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
- **Deuda técnica:**
- **Qué ha funcionado:**
- **Qué cambiar en el próximo sprint:**
