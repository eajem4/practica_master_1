# Sprint 01

**Estado:** Aprobado
**Inicio:** 2026-12-27
**Cierre:** —

## Objetivo

El responsable de personal podrá dar de alta empleados, consultarlos por su id y recuperarlos al
volver a arrancar la API.

## Historias

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-01 | Dar de alta a un empleado | M | — |
| HU-02 | Consultar un empleado | S | — |
| HU-03 | Recuperar los datos al arrancar | S | — |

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

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:**
- **Vuelven al backlog, y por qué:**
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
- **Deuda técnica:**
- **Qué ha funcionado:**
- **Qué cambiar en el próximo sprint:**
