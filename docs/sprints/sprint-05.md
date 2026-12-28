# Sprint 05

**Estado:** Cerrado
**Inicio:** 2026-12-28
**Cierre:** 2026-12-28

## Objetivo

El responsable de personal podrá consultar, corregir y anular contratos, ver en toda la empresa los que terminan entre
dos fechas y los que se solapan, y buscar empleados por su nombre.

## Historias

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-11 | Consultar un contrato | S | Terminada |
| HU-12 | Corregir un contrato | M | Terminada |
| HU-13 | Anular un contrato | M | Terminada |
| HU-14 | Ver los contratos que terminan entre dos fechas | S | Terminada |
| HU-15 | Buscar empleados por nombre | S | Terminada |
| HU-16 | Ver los contratos solapados | M | Terminada |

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

Ninguna tarea mezcla historias. Los CA en los que solo cambia la referencia van en la tarea de la historia que cambia su
regla: sus tests no se modifican y deben seguir en verde.

### S5-T01 — Consultar un contrato

- **Qué:** añadir `GET /contratos/{id_contrato}`, que devuelve el contrato o da 404 si no existe, e ignora los
  parámetros de la consulta.
- **Ficheros:** modifica `app/routers/contratos.py`, `app/storage.py` y `app/main.py`
- **Criterios:** CA-168 a CA-172, CA-278
- **Hecho cuando:** pasan los tests de esos CA y los de los sprints anteriores.

### S5-T02 — Corregir un contrato

- **Qué:** añadir `PUT /contratos/{id_contrato}`, con las mismas validaciones que el registro, que sustituye los datos del
  contrato sin cambiar su id ni su empleado y no deja rastro si el guardado falla.
- **Ficheros:** modifica `app/routers/contratos.py` y `app/storage.py`
- **Criterios:** CA-173 a CA-191
- **Hecho cuando:** pasan los tests de esos CA y los de S5-T01.

### S5-T03 — Cargar, guardar y mostrar la marca de anulado

- **Qué:** admitir la marca opcional `anulado` en el fichero (RN-28), rechazar los valores que no son `true` ni `false`, y
  mostrarla y guardarla solo en los contratos anulados. Al registrar se sigue ignorando.
- **Ficheros:** modifica `app/models.py` y `app/storage.py`; `app/routers/contratos.py`, si hace falta
- **Criterios:** CA-205, CA-206, CA-207, CA-220 a CA-224. Solo la referencia (RN-20 → RN-28): CA-11, CA-33, CA-34, CA-37,
  CA-38, CA-41, CA-79, CA-98, CA-107, CA-133 a CA-139, CA-166 y CA-167
- **Hecho cuando:** pasan los tests de esos CA, con los datos preparados en el fichero, y los de S5-T02.

### S5-T04 — Anular un contrato

- **Qué:** añadir `DELETE /contratos/{id_contrato}`, que marca el contrato como anulado sin borrarlo, y rechazar con 409 la
  corrección de un contrato anulado.
- **Ficheros:** modifica `app/routers/contratos.py` y `app/storage.py`
- **Criterios:** CA-192 a CA-204, CA-208
- **Hecho cuando:** pasan los tests de esos CA y los de S5-T03.

### S5-T05 — Los anulados en el listado de un empleado

- **Qué:** quitar los anulados del listado de contratos de un empleado y añadir el filtro opcional `anulados`, que se
  combina con `vencidos`.
- **Ficheros:** modifica `app/models.py` (también el comentario que cita RN-24, que pasa a RN-29), `app/storage.py` y
  `app/routers/contratos.py`
- **Criterios:** CA-209 a CA-219. Solo la referencia (RN-24 → RN-29 y RN-25 → RN-30): CA-140, CA-141, CA-143, CA-144,
  CA-146 a CA-148, CA-150, CA-151, CA-153 a CA-157, CA-159 a CA-161
- **Hecho cuando:** pasan los tests de esos CA y los de S5-T04. Aquí la gestión de un contrato queda completa: es el mejor
  punto para parar.

### S5-T06 — Contratos que terminan entre dos fechas

- **Qué:** añadir `GET /contratos`, con las fechas obligatorias `fin_desde` y `fin_hasta` y el filtro opcional `anulados`.
- **Ficheros:** modifica `app/models.py`, `app/storage.py` y `app/routers/contratos.py`
- **Criterios:** CA-225 a CA-243
- **Hecho cuando:** pasan los tests de esos CA y los de S5-T05.

### S5-T07 — Buscar empleados por nombre

- **Qué:** añadir el filtro opcional `nombre` a `GET /empleados`, con la comparación de RN-33.
- **Ficheros:** modifica `app/models.py`, `app/storage.py` y `app/routers/empleados.py`
- **Criterios:** CA-244 a CA-261, CA-279, CA-280. Solo la referencia (RN-17 → RN-32): CA-66 a CA-77
- **Hecho cuando:** pasan los tests de esos CA y los de los sprints anteriores. No depende de S5-T01 a S5-T06.

### S5-T08 — Ver los contratos solapados

- **Qué:** añadir `GET /contratos/solapados`, sin filtros, que da un aviso por cada pareja de contratos solapados. Su ruta
  no se puede confundir con la de `GET /contratos/{id_contrato}`.
- **Ficheros:** modifica `app/models.py`, `app/storage.py` y `app/routers/contratos.py`
- **Criterios:** CA-262 a CA-277
- **Hecho cuando:** pasan los tests de esos CA y la suite completa está en verde.

### Fase roja

**Nacen en verde** nueve CA Nuevos. Protegen lo que ya hace la API y deben seguir en verde al terminar:

| CA | Por qué ya pasa |
|----|-----------------|
| CA-205 | al registrar, `anulado` es hoy un campo desconocido y se ignora |
| CA-212 | sin anulados, el listado ya responde así: es justo lo que pide HU-13-C8 |
| CA-214, CA-217 | hoy `anulados` es un parámetro desconocido y ya da 422 con el mismo `loc` |
| CA-222, CA-223 | hoy la marca del fichero es un campo desconocido: ni se ve ni se guarda |
| CA-224 | hoy ya está dañado un fichero con ese salario o ese empleado, esté o no la marca |
| CA-252 | hoy `nombre` es un parámetro desconocido y ya da 422 con el mismo `loc` |
| CA-257 | sin buscar por nombre, el listado ya responde así: es justo lo que pide HU-15-C10 |

Los demás CA Nuevos deben empezar en rojo. Dos avisos para el `tester`:

- Hoy `/contratos…` no existe y FastAPI responde 404 con `{"detail": "Not Found"}`. Los tests que esperan un 404 deben
  comprobar también el cuerpo, `{"detail": "Contrato no encontrado"}`. También en CA-186, en su segunda petición.
- En CA-197 y en los demás que anulan o corrigen antes, hay que comprobar que esa primera petición da 200. Si no, CA-197
  pasaría hoy sin que exista la anulación.

Pasan antes de llegar a su tarea CA-204 y CA-271, en cuanto se puede corregir (S5-T02).

**Casos sueltos** de CA que, en conjunto, empiezan en rojo:

- **CA-209:** el caso `vencidos=false` nace en verde, porque su contrato ya está vencido y hoy tampoco aparece. Los otros
  dos nacen en rojo.
- **CA-213:** los cuatro casos nacen en rojo. En el de `vencidos=false`, hoy la marca del fichero se ignora y el listado
  muestra el indefinido, en lugar de `[]`.
- **CA-208:** los tres casos nacen en rojo, pero los de registrar y corregir pasan ya en S5-T03, en cuanto se conserva la
  marca. El de anular pasa en S5-T04.

### Cobertura

| CA | Cambio | Historia | Tarea |
|----|--------|----------|-------|
| CA-11 | Modificado (solo la referencia) | HU-01-C6 | S5-T03 |
| CA-33 | Modificado (solo la referencia) | HU-03-C4 | S5-T03 |
| CA-34 | Modificado (solo la referencia) | HU-03-C4 | S5-T03 |
| CA-37 | Modificado (solo la referencia) | HU-03-C1 | S5-T03 |
| CA-38 | Modificado (solo la referencia) | HU-03-C1 | S5-T03 |
| CA-41 | Modificado (solo la referencia) | HU-03-C4 | S5-T03 |
| CA-66 | Modificado (solo la referencia) | HU-05-C1 | S5-T07 |
| CA-67 | Modificado (solo la referencia) | HU-05-C2 | S5-T07 |
| CA-68 | Modificado (solo la referencia) | HU-05-C2 | S5-T07 |
| CA-69 | Modificado (solo la referencia) | HU-05-C3 | S5-T07 |
| CA-70 | Modificado (solo la referencia) | HU-05-C4 | S5-T07 |
| CA-71 | Modificado (solo la referencia) | HU-05-C5 | S5-T07 |
| CA-72 | Modificado (solo la referencia) | HU-05-C6 | S5-T07 |
| CA-73 | Modificado (solo la referencia) | HU-05-C7 | S5-T07 |
| CA-74 | Modificado (solo la referencia) | HU-05-C4, HU-05-C6 | S5-T07 |
| CA-75 | Modificado (solo la referencia) | HU-05-C8 | S5-T07 |
| CA-76 | Modificado (solo la referencia) | HU-05-C9 | S5-T07 |
| CA-77 | Modificado (solo la referencia) | HU-05-C10 | S5-T07 |
| CA-79 | Modificado (solo la referencia) | HU-06-C4 | S5-T03 |
| CA-98 | Modificado (solo la referencia) | HU-07-C3 | S5-T03 |
| CA-107 | Modificado (solo la referencia) | HU-08-C7 | S5-T03 |
| CA-133 | Modificado (solo la referencia) | HU-08-C7 | S5-T03 |
| CA-134 | Modificado (solo la referencia) | HU-08-C7 | S5-T03 |
| CA-135 | Modificado (solo la referencia) | HU-08-C7, HU-08-C31 | S5-T03 |
| CA-136 | Modificado (solo la referencia) | HU-08-C8 | S5-T03 |
| CA-137 | Modificado (solo la referencia) | HU-08-C4, HU-08-C30 | S5-T03 |
| CA-138 | Modificado (solo la referencia) | HU-08-C9, HU-08-C30 | S5-T03 |
| CA-139 | Modificado (solo la referencia) | HU-08-C6, HU-08-C10, HU-08-C12, HU-08-C14, HU-08-C30 | S5-T03 |
| CA-140 | Modificado (solo la referencia) | HU-09-C1 | S5-T05 |
| CA-141 | Modificado (solo la referencia) | HU-08-C8, HU-09-C2 | S5-T05 |
| CA-143 | Modificado (solo la referencia) | HU-09-C4 | S5-T05 |
| CA-144 | Modificado (solo la referencia) | HU-09-C5 | S5-T05 |
| CA-146 | Modificado (solo la referencia) | HU-08-C31, HU-09-C1 | S5-T05 |
| CA-147 | Modificado (solo la referencia) | HU-10-C1 | S5-T05 |
| CA-148 | Modificado (solo la referencia) | HU-10-C2 | S5-T05 |
| CA-150 | Modificado (solo la referencia) | HU-10-C4 | S5-T05 |
| CA-151 | Modificado (solo la referencia) | HU-10-C4, HU-10-C11 | S5-T05 |
| CA-153 | Modificado (solo la referencia) | HU-10-C5 | S5-T05 |
| CA-154 | Modificado (solo la referencia) | HU-10-C6 | S5-T05 |
| CA-155 | Modificado (solo la referencia) | HU-10-C6 | S5-T05 |
| CA-156 | Modificado (solo la referencia) | HU-10-C7 | S5-T05 |
| CA-157 | Modificado (solo la referencia) | HU-10-C8 | S5-T05 |
| CA-159 | Modificado (solo la referencia) | HU-10-C6, HU-10-C13 | S5-T05 |
| CA-160 | Modificado (solo la referencia) | HU-10-C1, HU-10-C6, HU-10-C14 | S5-T05 |
| CA-161 | Modificado (solo la referencia) | HU-10-C1 | S5-T05 |
| CA-166 | Modificado (solo la referencia) | HU-08-C30 | S5-T03 |
| CA-167 | Modificado (solo la referencia) | HU-08-C24, HU-08-C25, HU-08-C30 | S5-T03 |
| CA-168 | Nuevo | HU-11-C1 | S5-T01 |
| CA-169 | Nuevo | HU-11-C2, HU-11-C5, HU-11-C7 | S5-T01 |
| CA-170 | Nuevo | HU-11-C3 | S5-T01 |
| CA-171 | Nuevo | HU-11-C4 | S5-T01 |
| CA-172 | Nuevo | HU-11-C2, HU-11-C7 | S5-T01 |
| CA-173 | Nuevo | HU-12-C1 | S5-T02 |
| CA-174 | Nuevo | HU-12-C2 | S5-T02 |
| CA-175 | Nuevo | HU-12-C1, HU-12-C6 | S5-T02 |
| CA-176 | Nuevo | HU-12-C6 | S5-T02 |
| CA-177 | Nuevo | HU-12-C2 | S5-T02 |
| CA-178 | Nuevo | HU-12-C3 | S5-T02 |
| CA-179 | Nuevo | HU-12-C3 | S5-T02 |
| CA-180 | Nuevo | HU-12-C3 | S5-T02 |
| CA-181 | Nuevo | HU-12-C3 | S5-T02 |
| CA-182 | Nuevo | HU-12-C3, HU-12-C9 | S5-T02 |
| CA-183 | Nuevo | HU-12-C4 | S5-T02 |
| CA-184 | Nuevo | HU-12-C5, HU-12-C12 | S5-T02 |
| CA-185 | Nuevo | HU-12-C9 | S5-T02 |
| CA-186 | Nuevo | HU-12-C7 | S5-T02 |
| CA-187 | Nuevo | HU-12-C8 | S5-T02 |
| CA-188 | Nuevo | HU-12-C10 | S5-T02 |
| CA-189 | Nuevo | HU-12-C11 | S5-T02 |
| CA-190 | Nuevo | HU-12-C6, HU-12-C14 | S5-T02 |
| CA-191 | Nuevo | HU-12-C5, HU-12-C13 | S5-T02 |
| CA-192 | Nuevo | HU-13-C1, HU-13-C9 | S5-T04 |
| CA-193 | Nuevo | HU-13-C1, HU-13-C14 | S5-T04 |
| CA-194 | Nuevo | HU-13-C3 | S5-T04 |
| CA-195 | Nuevo | HU-13-C2, HU-13-C24 | S5-T04 |
| CA-196 | Nuevo | HU-13-C4 | S5-T04 |
| CA-197 | Nuevo | HU-13-C5 | S5-T04 |
| CA-198 | Nuevo | HU-13-C15 | S5-T04 |
| CA-199 | Nuevo | HU-13-C3, HU-13-C27 | S5-T04 |
| CA-200 | Nuevo | HU-13-C2, HU-13-C28 | S5-T04 |
| CA-201 | Nuevo | HU-13-C16, HU-13-C24 | S5-T04 |
| CA-202 | Nuevo | HU-13-C17 | S5-T04 |
| CA-203 | Nuevo | HU-13-C18, HU-13-C24 | S5-T04 |
| CA-204 | Nuevo | HU-13-C14, HU-13-C19, HU-13-C29 | S5-T04 |
| CA-205 | Nuevo | HU-13-C13, HU-13-C14, HU-13-C29 | S5-T03 |
| CA-206 | Nuevo | HU-13-C9 | S5-T03 |
| CA-207 | Nuevo | HU-13-C1, HU-13-C3, HU-13-C26 | S5-T03 |
| CA-208 | Nuevo | HU-13-C1, HU-13-C3, HU-13-C26 | S5-T04 |
| CA-209 | Nuevo | HU-13-C6 | S5-T05 |
| CA-210 | Nuevo | HU-13-C7 | S5-T05 |
| CA-211 | Nuevo | HU-13-C7, HU-13-C14 | S5-T05 |
| CA-212 | Nuevo | HU-13-C8 | S5-T05 |
| CA-213 | Nuevo | HU-13-C6, HU-13-C20 | S5-T05 |
| CA-214 | Nuevo | HU-13-C12 | S5-T05 |
| CA-215 | Nuevo | HU-13-C12 | S5-T05 |
| CA-216 | Nuevo | HU-13-C21 | S5-T05 |
| CA-217 | Nuevo | HU-13-C22 | S5-T05 |
| CA-218 | Nuevo | HU-09-C5, HU-13-C7 | S5-T05 |
| CA-219 | Nuevo | HU-13-C10 | S5-T05 |
| CA-220 | Nuevo | HU-13-C11, HU-13-C25 | S5-T03 |
| CA-221 | Nuevo | HU-13-C11, HU-13-C25 | S5-T03 |
| CA-222 | Nuevo | HU-13-C23 | S5-T03 |
| CA-223 | Nuevo | HU-13-C14, HU-13-C23 | S5-T03 |
| CA-224 | Nuevo | HU-08-C30, HU-13-C1 | S5-T03 |
| CA-225 | Nuevo | HU-14-C1 | S5-T06 |
| CA-226 | Nuevo | HU-14-C2 | S5-T06 |
| CA-227 | Nuevo | HU-14-C3 | S5-T06 |
| CA-228 | Nuevo | HU-14-C4 | S5-T06 |
| CA-229 | Nuevo | HU-14-C5 | S5-T06 |
| CA-230 | Nuevo | HU-14-C6 | S5-T06 |
| CA-231 | Nuevo | HU-14-C7 | S5-T06 |
| CA-232 | Nuevo | HU-14-C8 | S5-T06 |
| CA-233 | Nuevo | HU-14-C9 | S5-T06 |
| CA-234 | Nuevo | HU-14-C10 | S5-T06 |
| CA-235 | Nuevo | HU-14-C10 | S5-T06 |
| CA-236 | Nuevo | HU-14-C11 | S5-T06 |
| CA-237 | Nuevo | HU-14-C12 | S5-T06 |
| CA-238 | Nuevo | HU-14-C12, HU-14-C14 | S5-T06 |
| CA-239 | Nuevo | HU-14-C13 | S5-T06 |
| CA-240 | Nuevo | HU-14-C13 | S5-T06 |
| CA-241 | Nuevo | HU-14-C13 | S5-T06 |
| CA-242 | Nuevo | HU-14-C13 | S5-T06 |
| CA-243 | Nuevo | HU-14-C14 | S5-T06 |
| CA-244 | Nuevo | HU-15-C1 | S5-T07 |
| CA-245 | Nuevo | HU-15-C2 | S5-T07 |
| CA-246 | Nuevo | HU-15-C2 | S5-T07 |
| CA-247 | Nuevo | HU-15-C2, HU-15-C13 | S5-T07 |
| CA-248 | Nuevo | HU-15-C3 | S5-T07 |
| CA-249 | Nuevo | HU-15-C3 | S5-T07 |
| CA-250 | Nuevo | HU-15-C4 | S5-T07 |
| CA-251 | Nuevo | HU-15-C5 | S5-T07 |
| CA-252 | Nuevo | HU-15-C6, HU-15-C17 | S5-T07 |
| CA-253 | Nuevo | HU-15-C7 | S5-T07 |
| CA-254 | Nuevo | HU-15-C7 | S5-T07 |
| CA-255 | Nuevo | HU-15-C8 | S5-T07 |
| CA-256 | Nuevo | HU-15-C9 | S5-T07 |
| CA-257 | Nuevo | HU-15-C10 | S5-T07 |
| CA-258 | Nuevo | HU-15-C10 | S5-T07 |
| CA-259 | Nuevo | HU-15-C11 | S5-T07 |
| CA-260 | Nuevo | HU-15-C12 | S5-T07 |
| CA-261 | Nuevo | HU-15-C2, HU-15-C12, HU-15-C14 | S5-T07 |
| CA-262 | Nuevo | HU-16-C1, HU-16-C11 | S5-T08 |
| CA-263 | Nuevo | HU-16-C2 | S5-T08 |
| CA-264 | Nuevo | HU-16-C2 | S5-T08 |
| CA-265 | Nuevo | HU-16-C3 | S5-T08 |
| CA-266 | Nuevo | HU-16-C3 | S5-T08 |
| CA-267 | Nuevo | HU-16-C4 | S5-T08 |
| CA-268 | Nuevo | HU-16-C5 | S5-T08 |
| CA-269 | Nuevo | HU-16-C6 | S5-T08 |
| CA-270 | Nuevo | HU-16-C7 | S5-T08 |
| CA-271 | Nuevo | HU-16-C8 | S5-T08 |
| CA-272 | Nuevo | HU-16-C9 | S5-T08 |
| CA-273 | Nuevo | HU-16-C10, HU-16-C14 | S5-T08 |
| CA-274 | Nuevo | HU-16-C12 | S5-T08 |
| CA-275 | Nuevo | HU-16-C13, HU-16-C14 | S5-T08 |
| CA-276 | Nuevo | HU-16-C15 | S5-T08 |
| CA-277 | Nuevo | HU-16-C16 | S5-T08 |
| CA-278 | Nuevo | HU-11-C6 | S5-T01 |
| CA-279 | Nuevo | HU-15-C15 | S5-T07 |
| CA-280 | Nuevo | HU-15-C16 | S5-T07 |

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:** HU-11, HU-12, HU-13, HU-14, HU-15 y HU-16. Objetivo cumplido. No queda ninguna historia
  pendiente en el backlog.
- **Vuelven al backlog, y por qué:** ninguna.
- **Ajuste hecho:** declarar en la documentación de la API (`/docs`) el 422 que `GET /contratos/solapados` devuelve si
  recibe un parámetro. Lo pidió el humano a raíz del aviso del `qa-tester`, lo hizo el `desarrollador` en
  `app/routers/contratos.py` y está en el commit `0303034`. La API responde igual. No se anotó aquí al pedirlo, sino al
  cerrar (parte del hallazgo I1 del `criticator`).
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
  - **Tests y mypy:** 413 tests en verde (185 nuevos y 228 anteriores, sin cambios) y `mypy app` sin errores, según el
    `qa-tester`.
  - **`qa-tester` (spec v5.2, commit `e6e0716`):** OK con avisos, 0 KO y sin regresiones: en OK los 113 CA nuevos (CA-168
    a CA-280); en los 47 modificados solo cambia la referencia. Sin hallazgos de estilo en `app/`, y los tests detectaron
    los 19 fallos provocados. Un WARNING, el 422 sin declarar, resuelto con el ajuste.
  - **`qa-tester`, segunda revisión (ajuste y `README.md`, commit `0369f4d`):** OK, 0 KO y 0 WARNING.
  - **`criticator` (`final`, commit `0369f4d`):** APTO, sin BLOQUEANTES ni riesgos de rúbrica. Los 97 criterios tienen CA,
    tarea y test, y las seis historias cumplen la definición de terminado. Dio tres detalles:
    - **I1:** textos desfasados en el backlog y el ajuste sin anotar. Corregido en este cierre.
    - **S1:** el ejemplo de contratos solapados de `README.md` usaba contratos que no tiene quien sigue los pasos. El
      humano aceptó aclararlo, y está cambiado.
    - **S2:** el 422 del nombre `test_ca238_243_422_avisa_de_las_dos_fechas` es el código de respuesta, no un CA. No se
      cambia: `test_ca162_422_…` sigue el mismo estilo.
  - **Rúbrica:** sigue cubierta por completo.
- **Deuda técnica:** ninguna en el backlog. No se ha probado con Python 3.13 (solo con 3.14.4) ni en Windows: los ocho
  tests que allí se omiten se han medido con una simulación.
- **Qué ha funcionado:** (propuestas; las revisa el humano)
  - Revisar el plan antes de escribir los tests: el `criticator` dio NO APTO a la spec v5.1 porque un CA no comprobaba de
    verdad HU-13-C6, y se corrigió en la v5.2.
  - Ordenar las historias por dependencias y no mezclarlas en las tareas: las seis cupieron en un sprint.
  - Ningún KO ni vuelta atrás en los pasos 7 y 8.
- **Qué cambiar en el próximo sprint:**
  - Anotar cada `Ajuste` pedido con un sprint abierto en el fichero del sprint, en ese momento. Ya se propuso en el
    sprint 04 y volvió a ocurrir. El humano lo ha aceptado y ya está en `AGENTS.md`.
  - El `criticator` propuso también vaciar "Pendientes de la spec" en cuanto se resuelve. No pasa a `AGENTS.md`: se limpia
    al cerrar.
