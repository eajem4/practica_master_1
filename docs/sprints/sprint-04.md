# Sprint 04

**Estado:** Aprobado
**Inicio:** 2026-12-27
**Cierre:** —

## Objetivo

El responsable de personal podrá registrar los contratos de un empleado y consultarlos, todos o solo los
vencidos, sin perderlos al volver a arrancar la API.

## Historias

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-08 | Registrar un contrato de un empleado | M | — |
| HU-09 | Listar los contratos de un empleado | S | — |
| HU-10 | Ver solo los contratos vencidos | S | — |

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

<!-- La rellena el arquitecto -->

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:**
- **Vuelven al backlog, y por qué:**
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
- **Deuda técnica:**
- **Qué ha funcionado:**
- **Qué cambiar en el próximo sprint:**
