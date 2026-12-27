# Sprint 01

**Estado:** Cerrado
**Inicio:** 2026-12-27
**Cierre:** 2026-12-27

## Objetivo

El responsable de personal podrá dar de alta empleados, consultarlos por su id y recuperarlos al
volver a arrancar la API.

## Historias

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-01 | Dar de alta a un empleado | M | Terminada |
| HU-02 | Consultar un empleado | S | Terminada |
| HU-03 | Recuperar los datos al arrancar | S | Terminada |

El detalle y los criterios están en `docs/backlog.md`.

**Nota sobre HU-01-C9** (email repetido aunque el otro empleado esté de baja): en este sprint todavía
no se puede dar de baja a nadie, porque HU-07 no entra. Para comprobarlo hay que partir de datos ya
guardados con un empleado inactivo.

## Fuera del sprint

- Listar y filtrar empleados (HU-04 y HU-05): solo se consultan de uno en uno, por su id.
- Actualizar y dar de baja empleados (HU-06 y HU-07).
- Todo lo relacionado con contratos (HU-08, HU-09 y HU-10).

## Tareas

### S1-T01 — Alta de empleados en memoria

- **Qué:** crear los modelos `EmpleadoCrear` y `Empleado`, el enum de cargo y `POST /empleados`, con
  la asignación del id, el email en minúsculas y el nombre sin espaciado al principio ni al final;
  `storage.reset()` vacía el directorio.
- **Ficheros:** crea `app/models.py` y `app/routers/empleados.py`; modifica `app/storage.py` y
  `app/main.py`
- **Criterios:** CA-01, CA-02, CA-12, CA-14, CA-17, CA-18, CA-19
- **Hecho cuando:** pasan los tests de esos CA.

### S1-T02 — Consulta por id

- **Qué:** añadir `GET /empleados/{id}`, con 404 y su mensaje si el empleado no existe.
- **Ficheros:** modifica `app/routers/empleados.py` y `app/storage.py`
- **Criterios:** CA-20, CA-22, CA-23, CA-39
- **Hecho cuando:** pasan los tests de esos CA.

### S1-T03 — Rechazo de altas no válidas

- **Qué:** completar las validaciones del alta (422) y rechazar el email repetido (409), sin guardar
  nada.
- **Ficheros:** modifica `app/models.py`, `app/routers/empleados.py` y `app/storage.py`
- **Criterios:** CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-15, CA-35
- **Hecho cuando:** pasan los tests de esos CA.

### S1-T04 — Guardado tras cada alta y carga al arrancar

- **Qué:** guardar el directorio en el fichero de datos en cada alta y cargarlo con `storage.cargar()`
  al arrancar la aplicación, también si el fichero no existe y sin normalizar lo que ya contiene.
- **Ficheros:** modifica `app/storage.py`, `app/routers/empleados.py` y `app/main.py`
- **Criterios:** CA-10, CA-11, CA-13, CA-16, CA-21, CA-24, CA-25, CA-26, CA-27, CA-28, CA-29,
  CA-36, CA-37, CA-38
- **Hecho cuando:** pasan los tests de esos CA y los de las tareas anteriores.

### S1-T05 — Fichero de datos dañado

- **Qué:** detener el arranque con un `ValueError` que indica la ruta, sin modificar el fichero.
- **Ficheros:** modifica `app/storage.py`
- **Criterios:** CA-30, CA-31, CA-32, CA-33, CA-34, CA-40, CA-41
- **Hecho cuando:** pasan los tests de esos CA y los de las tareas anteriores.

### S1-T06 — Rechazo de texto no codificable en UTF-8

- **Qué:** rechazar con 422 el alta con texto no codificable en `nombre`, `email` o `cargo`, y devolver
  la forma reducida del 422 cuando el cuerpo estándar llevaría ese texto. CA-47 y CA-52 ya se cumplen con
  el código actual: sus tests nacen en verde y protegen ese comportamiento.
- **Ficheros:** modifica `app/models.py` y `app/main.py`
- **Criterios:** CA-42, CA-43, CA-44, CA-45, CA-46, CA-47, CA-51, CA-52
- **Hecho cuando:** pasan los tests de esos CA y los de S1-T01 a S1-T05.

### S1-T07 — Guardado seguro

- **Qué:** guardar sin riesgo de dañar el fichero de datos (RN-13): escribir todo el contenido en un
  fichero temporal de la misma carpeta y sustituir el original de una vez con `os.replace`. Si algo falla
  con un error, se borra el temporal y no se registra al empleado; un temporal abandonado no impide los
  guardados siguientes. CA-49 ya se cumple con el código actual: su test nace en verde y protege ese
  comportamiento.
- **Sin CA:** la interrupción del proceso y el tratamiento del temporal se comprueban revisando el código
  en el paso 7.
- **Ficheros:** modifica `app/storage.py`
- **Criterios:** CA-48, CA-49, CA-50
- **Hecho cuando:** pasan los tests de esos CA y la suite completa está en verde.

### S1-T08 — Rechazo de números no finitos

- **Qué:** devolver la forma reducida del 422 cuando el cuerpo estándar no se puede enviar porque lleva
  `NaN`, `Infinity`, `-Infinity` o un número que desborda (P-15), sin cambiar los 422 que sí se envían.
  CA-57 ya se cumple con el código actual: su test nace en verde y protege ese comportamiento.
- **Ficheros:** modifica `app/main.py`
- **Criterios:** CA-53, CA-54, CA-55, CA-56, CA-57
- **Hecho cuando:** pasan los tests de esos CA y los de S1-T01 a S1-T07.

### S1-T09 — Rechazo de cuerpos que no son UTF-8 sin `Content-Type` JSON

- **Qué:** devolver la forma reducida del 422 también cuando el cuerpo estándar llevaría bytes que no son
  UTF-8 o no se puede enviar por cualquier otro motivo (P-15, P-17). El 400 de FastAPI no se toca (P-16):
  CA-59 y CA-60 ya se cumplen con el código actual y sus tests nacen en verde.
- **Sin CA:** P-17 se comprueba revisando el código en el paso 7. La forma reducida se usa también cuando el
  envío falla con `RecursionError`, que no es un `ValueError`. Se decide al crear la respuesta estándar,
  incluida la conversión de los datos recibidos, y no con una comprobación previa.
- **Ficheros:** modifica `app/main.py`
- **Criterios:** CA-58, CA-59, CA-60
- **Hecho cuando:** pasan los tests de esos CA y los de S1-T01 a S1-T08.

### S1-T10 — Rechazo del email que deja de ser válido en minúsculas

- **Qué:** rechazar con el 422 estándar el alta cuyo email, ya pasado a minúsculas, no es válido para
  `EmailStr` (RN-02), en lugar de fallar con 500 al crear el empleado.
- **Ficheros:** modifica `app/models.py`
- **Criterios:** CA-61
- **Hecho cuando:** pasa el test de ese CA y la suite completa está en verde.

### Cobertura

| CA | Cambio | Historia | Tarea |
|----|--------|----------|-------|
| CA-01 | Nuevo | HU-01-C1 | S1-T01 |
| CA-02 | Nuevo | HU-01-C2 | S1-T01 |
| CA-03 | Nuevo | HU-01-C3 | S1-T03 |
| CA-04 | Nuevo | HU-01-C4 | S1-T03 |
| CA-05 | Nuevo | HU-01-C5 | S1-T03 |
| CA-06 | Nuevo | HU-01-C5 | S1-T03 |
| CA-07 | Nuevo | HU-01-C5 | S1-T03 |
| CA-08 | Nuevo | HU-01-C10 | S1-T03 |
| CA-09 | Nuevo | HU-01-C10 | S1-T03 |
| CA-10 | Nuevo | HU-01-C6 | S1-T04 |
| CA-11 | Nuevo | HU-01-C6 | S1-T04 |
| CA-12 | Nuevo | HU-01-C7 | S1-T01 |
| CA-13 | Nuevo | HU-01-C7 | S1-T04 |
| CA-14 | Nuevo | HU-01-C8 | S1-T01 |
| CA-15 | Nuevo | HU-01-C9 | S1-T03 |
| CA-16 | Nuevo | HU-01-C9 | S1-T04 |
| CA-17 | Nuevo | HU-01-C11 | S1-T01 |
| CA-18 | Nuevo | HU-01-C1 | S1-T01 |
| CA-19 | Nuevo | HU-01-C1 | S1-T01 |
| CA-20 | Nuevo | HU-02-C1 | S1-T02 |
| CA-21 | Nuevo | HU-02-C1 | S1-T04 |
| CA-22 | Nuevo | HU-02-C2 | S1-T02 |
| CA-23 | Nuevo | HU-02-C2 | S1-T02 |
| CA-24 | Nuevo | HU-03-C1 | S1-T04 |
| CA-25 | Nuevo | HU-03-C1 | S1-T04 |
| CA-26 | Nuevo | HU-03-C2 | S1-T04 |
| CA-27 | Nuevo | HU-03-C2 | S1-T04 |
| CA-28 | Nuevo | HU-03-C3 | S1-T04 |
| CA-29 | Nuevo | HU-03-C3 | S1-T04 |
| CA-30 | Nuevo | HU-03-C4 | S1-T05 |
| CA-31 | Nuevo | HU-03-C4 | S1-T05 |
| CA-32 | Nuevo | HU-03-C4 | S1-T05 |
| CA-33 | Nuevo | HU-03-C4 | S1-T05 |
| CA-34 | Nuevo | HU-03-C4 | S1-T05 |
| CA-35 | Nuevo | HU-01-C10 | S1-T03 |
| CA-36 | Nuevo | HU-01-C9 | S1-T04 |
| CA-37 | Nuevo | HU-03-C1 | S1-T04 |
| CA-38 | Nuevo | HU-03-C1 | S1-T04 |
| CA-39 | Nuevo | HU-02-C2 | S1-T02 |
| CA-40 | Nuevo | HU-03-C4 | S1-T05 |
| CA-41 | Nuevo | HU-03-C4 | S1-T05 |
| CA-42 | Nuevo | HU-01-C6 | S1-T06 |
| CA-43 | Nuevo | HU-01-C3 | S1-T06 |
| CA-44 | Nuevo | HU-01-C4 | S1-T06 |
| CA-45 | Nuevo | HU-01-C3, HU-01-C4, HU-01-C6 | S1-T06 |
| CA-46 | Nuevo | HU-01-C5 | S1-T06 |
| CA-47 | Nuevo | HU-01-C1 | S1-T06 |
| CA-48 | Nuevo | HU-03-C2 | S1-T07 |
| CA-49 | Nuevo | HU-01-C6 | S1-T07 |
| CA-50 | Nuevo | HU-03-C3 | S1-T07 |
| CA-51 | Nuevo | HU-01-C3 | S1-T06 |
| CA-52 | Nuevo | HU-01-C3 | S1-T06 |
| CA-53 | Nuevo | HU-01-C5 | S1-T08 |
| CA-54 | Nuevo | HU-01-C3, HU-01-C4 | S1-T08 |
| CA-55 | Nuevo | HU-01-C5 | S1-T08 |
| CA-56 | Nuevo | HU-01-C5 | S1-T08 |
| CA-57 | Nuevo | HU-01-C1 | S1-T08 |
| CA-58 | Nuevo | HU-01-C5 | S1-T09 |
| CA-59 | Nuevo | HU-01-C5 | S1-T09 |
| CA-60 | Nuevo | HU-01-C5 | S1-T09 |
| CA-61 | Nuevo | HU-01-C3 | S1-T10 |

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:** HU-01, HU-02 y HU-03. Objetivo cumplido.
- **Vuelven al backlog, y por qué:** ninguna.
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
  - **Tests y mypy:** 75 casos en verde y `mypy app` sin errores, según el `qa-tester`.
  - **`qa-tester` (tercera auditoría, spec v1.8):** OK con warnings: 61 CA OK, 0 KO y 2 WARNING. Sin
    regresión y con `db/empleados.json` intacto.
  - **Auditorías anteriores:** la primera (spec v1.2) dio KO-1, un alta con texto no codificable en UTF-8
    que vaciaba el fichero de datos; se corrigió con S1-T06 y S1-T07. Al corregirlo aparecieron otros
    errores 500 en el alta, resueltos con S1-T08, S1-T09 y S1-T10. La segunda (spec v1.6) dio KO-2: la spec
    no contemplaba los límites de lectura; se documentaron en las versiones 1.7 y 1.8.
  - **`criticator` (`final`):** APTO, sin BLOQUEANTES, riesgos de rúbrica ni incoherencias. Sus dos
    sugerencias ya están aplicadas en `README.md` y `AGENTS.md`.
  - **Rúbrica:** cubierto el criterio 1 y parte del 3 y del 5. El resto sigue en HU-04 a HU-10.
- **Deuda técnica:** los dos ajustes de "Ajustes pendientes" de `docs/backlog.md`: documentar el
  `ValueError` del guardado (W-2) y activar `disallow_untyped_defs` en mypy. Además, HU-08 tendrá que
  cambiar RN-07, porque hoy un fichero con contratos se trata como dañado.
- **Qué ha funcionado:** (propuestas; las revisa el humano)
  - Escribir los tests antes que el código.
  - Reproducir cada hallazgo antes de corregirlo.
  - Probar los arreglos en una copia temporal.
- **Qué cambiar en el próximo sprint:** (propuestas; el humano decide cuáles pasan a `AGENTS.md`)
  - La spec se reabrió varias veces por casos límite. Propuesta: es KO lo que incumple un CA, puede dañar
    datos o falla con un uso razonable; un caso artificioso que no afecta a nada de eso es WARNING y no
    reabre la spec.
  - Agrupar los hallazgos de una auditoría en una sola corrección de la spec.
