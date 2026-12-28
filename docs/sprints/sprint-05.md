# Sprint 05

**Estado:** Aprobado
**Inicio:** 2026-12-28
**Cierre:** —

## Objetivo

El responsable de personal podrá consultar, corregir y anular contratos, ver en toda la empresa los que terminan entre
dos fechas y los que se solapan, y buscar empleados por su nombre.

## Historias

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-11 | Consultar un contrato | S | — |
| HU-12 | Corregir un contrato | M | — |
| HU-13 | Anular un contrato | M | — |
| HU-14 | Ver los contratos que terminan entre dos fechas | S | — |
| HU-15 | Buscar empleados por nombre | S | — |
| HU-16 | Ver los contratos solapados | M | — |

El detalle y los criterios están en `docs/backlog.md`. El humano aprobó el sprint el 2026-12-28, con las seis historias.

**Excepción de tamaño:** lo habitual es un máximo de 3 historias por sprint. El humano decidió expresamente el
2026-12-28 hacer las seis en este, en lugar de repartirlas en dos.

**No es un sprint del enunciado:** son ideas del humano. La rúbrica ya está cubierta desde el sprint 04 y no puede
empeorar. Al terminar, el humano subirá el proyecto a GitHub.

## Orden recomendado

La tabla ya sigue este orden. Respeta las dependencias, y después de cada historia queda algo que funciona:

1. **HU-11, consultar:** es la base para comprobar las dos siguientes.
2. **HU-12, corregir:** necesita HU-11.
3. **HU-13, anular:** necesita HU-11 y HU-12. Es la que más cambia lo que ya existe.
4. **HU-14, entre dos fechas:** necesita HU-13, porque no muestra los anulados si no se piden.
5. **HU-15, buscar por nombre:** no depende de ninguna otra. Puede moverse de sitio sin afectar a las demás.
6. **HU-16, solapados:** necesita HU-12 y HU-13. Va la última porque es la única con prioridad `Baja`.

**Si hiciera falta parar antes:** el mejor punto es después de HU-13, que completa la gestión de un contrato; también
vale después de HU-14 o de HU-15. Para que sea posible, conviene que ninguna tarea mezcle historias. Las que no se
terminen vuelven al backlog, y sus criterios y tests no pueden quedar en la spec ni en la suite como si estuvieran
hechos.

## Avisos para el arquitecto

**Reglas que cambian.** El humano aprobó el 2026-12-28 estos cambios. Las antiguas no se borran: se marcan como
sustituidas y se crean otras con el siguiente número libre.

- **RN-20** (HU-13): el fichero admite además la marca de anulado, que es opcional.
- **RN-24 y RN-25** (HU-13): el listado de un empleado y el filtro de vencidos dejan fuera los anulados si no se piden,
  y se admite el filtro de anulados.
- **RN-17** (HU-15): el listado de empleados admite también buscar por nombre.
- **P-26** (HU-13 y HU-15): cambia la lista de datos conocidos en los dos listados. Lo demás se sigue rechazando.
- **"Fuera de alcance" (§2):** salen consultar y modificar un contrato y buscar por nombre. Siguen fuera borrar
  contratos de forma definitiva, buscar por email y filtrar los contratos por tipo.

**Lo que no puede cambiar:**

- **Formato anterior:** los ficheros ya guardados se cargan sin migración (HU-13-C10), y hace falta un CA que lo
  compruebe.
- **Contratos sin anular:** se ven y se guardan con sus seis datos, como hasta ahora (HU-13-C14). Los CA de los sprints
  anteriores, que no tienen anulados, deberían seguir valiendo; si alguno tiene que cambiar, hay que avisar al humano.
- **Conservar los anulados:** el alta, la actualización y la baja de empleados, y el registro y la corrección de otros
  contratos, mantienen los contratos anulados con su marca. Conviene comprobarlo.
- **Rúbrica:** registrar y listar contratos, con el filtro de vencidos, siguen funcionando igual sin anulados.

**Casos que se cruzan, ya resueltos en el backlog:**

| Caso | Qué pasa | Criterios |
|------|----------|-----------|
| Varios errores al corregir | Se avisa solo del primero: datos no válidos, no existe, anulado | HU-12-C9, HU-13-C17 |
| Empleado de baja | Sus contratos se consultan, se corrigen y se anulan, y aparecen entre dos fechas y en los solapes. No admite contratos nuevos | HU-11-C3, HU-12-C11, HU-13-C15, HU-14-C4, HU-16-C6, HU-08-C15 |
| Anulados en el listado de un empleado y entre dos fechas | No aparecen; si se piden, se reciben solo los anulados | HU-13-C6, HU-13-C7, HU-14-C11, HU-14-C13 |
| Anulados en los solapes | No cuentan, y no se pueden pedir | HU-16-C5, HU-16-C9 |
| Anulado al consultarlo por su id | Se recibe, con su marca | HU-13-C9 |
| Marca de anulado | Solo se ve y se guarda en los anulados | HU-13-C14, HU-13-C23 |
| Enviar "anulado" al registrar o corregir | Se ignora: ni anula ni deshace una anulación. Un contrato anulado no se corrige | HU-13-C13, HU-13-C18, HU-13-C19 |

**Reglas que hoy no hablan de lo nuevo** y hay que ampliar. No hay contradicción:

- **Guardado y rechazos:** RN-08, RN-13 y RN-23. Si falla el guardado de una corrección o una anulación, el contrato
  queda como estaba.
- **Datos que no se pueden leer o enviar:** RN-12, RN-14, RN-15 y P-15, también en las consultas nuevas.
- **id_contrato no válido** al consultar, corregir o anular: lo mismo que con el id de empleado (P-05, P-12 y P-21).

**Respuestas que los criterios no fijan**, como el texto exacto de los avisos: se anotan como `P-xx` y el humano decide
al aprobar la spec. Si alguna concreta un comportamiento que ninguna historia recoge, el `product-owner` lo añade al
backlog en ese momento.

## Aviso para quien compare con `cierre-04`

En `main`, después de esa etiqueta, el humano hizo un commit propio, `3844af3`: pasa a inglés `AGENTS.md`, los agentes y
las skills, y amplía `README.md`. Al comparar con `cierre-04` aparecerán esos cambios. **No son trabajo de este sprint**
ni un hallazgo: para ver solo lo del sprint, conviene comparar con `3844af3`.

## Fuera del sprint

- Borrar contratos de forma definitiva y deshacer una anulación (HU-13-C18).
- Cambiar un contrato de empleado (HU-12-C7).
- Impedir los contratos solapados, o avisar de ellos al registrarlos o corregirlos (HU-16-C8).
- Consultar los solapes de un solo empleado o filtrarlos (HU-16-C9 y HU-16-C10).
- Pedir los contratos que terminan antes o después de una sola fecha: hacen falta las dos (HU-14-C12).
- Buscar empleados por email, y filtrar los contratos por tipo.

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
