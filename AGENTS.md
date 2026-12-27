# AGENTS.md — API de directorio de empleados con FastAPI

API que administra los empleados de una empresa y sus contratos laborales. La construye, **por
sprints**, un equipo de subagentes que trabajan **en secuencia** y se lanzan a mano.

Si las instrucciones de un agente contradicen este fichero, **manda este fichero**. Aquí está lo
común a todos; el detalle de cada trabajo está en `.claude/agents/`.

## Entorno

- Python 3.13 o 3.14.
- Todo se instala en el entorno virtual `.venv`. **Nunca** con `pip` global, con `sudo` ni fuera de
  `.venv`. Lo crea el humano: `python3 -m venv .venv`.
- Cada orden se ejecuta en una shell nueva, así que **no basta con activar el venv**: usa siempre la
  ruta `.venv/bin/python` (en Windows, `.venv\Scripts\python`).
- `requirements.txt` tiene lo necesario para **ejecutar y probar** la API: `fastapi`,
  `uvicorn[standard]`, `pytest`, `httpx2`, `mypy`, `pydantic` y `email-validator`.
- Una dependencia nueva se instala en `.venv` y se añade a mano a `requirements.txt`, sin volcar
  `pip freeze`. **No fijes versiones**: solo el nombre del paquete.

| Acción | Orden |
|---|---|
| Instalar | `.venv/bin/python -m pip install -r requirements.txt` |
| Arrancar la API | `.venv/bin/python -m uvicorn app.main:app --reload` → http://127.0.0.1:8000/docs |
| Tests | `.venv/bin/python -m pytest -v` (no `pytest` a secas: podría no encontrar `app`) |
| Comprobar tipos | `.venv/bin/python -m mypy app` |

## Sprints

- **Agile:** el trabajo avanza en sprints pequeños, y cada uno termina con algo que funciona. **SDD:**
  se especifica antes de programar. **TDD:** el test se escribe antes que el código.
- El **sprint 0** es el esqueleto vacío que crea la skill `arquitectura-skill`: sin historias, CA ni
  tests. Después **no se regenera nada**: se trabaja siempre sobre lo que hay.
- Las historias salen de `docs/PA01_act1.md`: todo lo que pide debe estar en el backlog. La spec **no
  se adelanta**: solo crece con las historias del sprint en curso.
- La rúbrica se cubre entre todos los sprints. Lo que siga pendiente en el backlog no es un
  BLOQUEANTE, salvo en el sprint que el humano señale como **último**.
- El humano indica el número de sprint al lanzar cada agente. Si falta, el agente lo pide y para.
- Solo se trabaja en las historias del sprint; lo que surja por el camino va al backlog.
- **Ajuste:** cambio suelto que pide el humano y que no altera el comportamiento de la API. No lleva
  número de sprint, CA ni tests nuevos: lo hace el `desarrollador`, lo revisa el `qa-tester` y el humano
  hace el commit. Si cambia rutas, campos, códigos o mensajes, no es un ajuste y entra por la spec.
- El paso 2 solo empieza con el sprint en estado `Aprobado`, y el paso 4, con la spec en estado
  `Aprobada`. Aprueba siempre el humano; el `product-owner` y el `arquitecto` solo lo anotan.

### Documentos

| Fichero | Contenido |
|---|---|
| `docs/backlog.md` | Todas las historias `HU-xx`, con sus criterios `HU-xx-C1`, prioridad y estado |
| `docs/sprints/sprint-NN.md` | Encargo del sprint: objetivo, historias elegidas, tareas y cierre |
| `docs/spec.md` | Especificación **única y acumulativa**: describe toda la API, no solo el sprint |
| `docs/PA01_act1.md` | Enunciado y rúbrica: origen de las historias. No lo modifica nadie |

### Trazabilidad

`HU-xx-C1` → `CA-xx` (spec) → `S1-T01` (tarea) → test → código.

- Los ID (`HU`, `CA`, `RN`, `P`) **nunca se reutilizan**. El primero libre es el siguiente al mayor
  de `docs/spec.md`, historial incluido (para `HU`, de `docs/backlog.md`). Si no hay ninguno, es el 01.
- Las tareas se numeran por sprint: `S1-T01`, `S1-T02`…
- Cada criterio de cada historia del sprint tiene al menos un CA.
- `docs/spec.md` se **edita**, no se reescribe. Cada sprint sube la versión y añade una fila al
  historial, con los CA **Nuevos**, **Modificados** y **Eliminados** y la historia de la que vienen.

### Compatibilidad y cambios

- **Regresión:** desde el sprint 2, los tests de los CA que el sprint no modifica ni elimina siguen
  siempre en verde.
- Si una historia contradice una `P-xx` o `RN-xx`, la antigua no se borra: se marca como sustituida y
  se crea una nueva, aprobada por el humano.
- Si una historia cambia algo que evalúa la rúbrica, se avisa al humano antes de seguir.
- Todo campo nuevo de `db/empleados.json` es opcional, tiene valor por defecto o incluye una
  migración, y un CA comprueba que se carga un fichero con el formato anterior.
- **Un cambio de comportamiento entra siempre por la spec, nunca directamente por el código.**
- Si el humano decide una `P-xx` con un comportamiento que ninguna historia recoge, aunque solo concrete una
  respuesta que ve el usuario, el `product-owner` lo añade también al backlog en ese momento, sin esperar
  al cierre.
- Si el paso 7 u 8 encuentra un problema, se vuelve al agente responsable y se repite hasta el 8.
- **KO o WARNING:** es KO lo que incumple un CA, puede dañar datos o falla con un uso razonable. Un caso
  artificioso que no afecta a nada de eso es WARNING y no reabre la spec. Los demás motivos de KO del
  `qa-tester` (tests, mypy y normas obligatorias) siguen igual.
- Los hallazgos de una misma auditoría se corrigen juntos, en un solo cambio de la spec.
- Si cambia una spec ya aprobada, el `arquitecto` la devuelve a `Borrador (sprint NN)` y sube su
  versión; la revisa el `criticator` (`plan`), la aprueba el humano y se sigue desde el paso 4.
- Un error de un sprint cerrado entra en el backlog con prioridad `Alta`; si es urgente, se abre un
  sprint solo con él. El sprint cerrado no se reabre.

### Definición de hecho

Una historia está terminada solo si cumple todo esto; no hay historias terminadas a medias:

- [ ] Todos sus criterios tienen CA, y todos sus CA tienen test.
- [ ] La suite completa está en verde y `mypy app` no da errores.
- [ ] El `qa-tester` no da ningún KO y el `criticator`, ningún BLOQUEANTE.
- [ ] `README.md` describe el comportamiento nuevo.

### Git

- Los agentes solo leen git (`status`, `diff`, `log`). Todo lo que lo modifica, y las subidas a
  GitHub, es del humano. Ramas, commits y cierre del sprint: skill `git-sprints`.
- Los agentes comparan con la etiqueta del sprint anterior, `cierre-NN` (la del sprint 0 es
  `cierre-00`), así que no se mueve ni se borra.

## Flujo de trabajo

Es **secuencial y manual**: el humano lanza cada agente y revisa su salida antes de pasar al
siguiente. Ningún agente lanza a otro.

| Paso | Agente | Lee | Produce | Condición de salida |
|---|---|---|---|---|
| 0 | `product-owner` (`backlog`) | `docs/PA01_act1.md`, ideas del humano, backlog, spec | `docs/backlog.md` | Hay al menos una historia preparada, sin dudas abiertas |
| 1 | `product-owner` (`planificar`) | backlog, spec, sprint anterior | `docs/backlog.md`, `docs/sprints/sprint-NN.md` | El humano aprueba el objetivo y las historias |
| 2 | `arquitecto` | sprint, backlog, spec, `app/` | `docs/spec.md` y sección "Tareas" del sprint | El humano revisa la spec |
| 3 | `criticator` (`plan`) | sprint, backlog, spec | informe | El humano resuelve los hallazgos y aprueba la spec |
| 4 | `tester` | spec, sprint, `tests/` | `tests/` | Tests del sprint en rojo y **regresión en verde** |
| 5 | `desarrollador` | spec, sprint, `tests/` | `app/` | **Todos** los tests pasan (fase verde) |
| 6 | `refactorizador` | ficheros de `app/` cambiados en el sprint | esos ficheros, tipados y documentados | Tests en verde y `mypy` sin errores |
| 7 | `qa-tester` | spec, sprint, `app/`, `tests/` | informe OK / KO / WARNING: CA del sprint, regresión y PEP 8 | Sin KO. El humano actualiza `README.md` antes del paso 8 |
| 8 | `criticator` (`final`) | todo | informe | Sin BLOQUEANTE |
| 9 | `product-owner` (`cerrar`) | informes de los pasos 7 y 8 | cierre del sprint y backlog al día | El humano une la rama a `main` y la etiqueta |

- El paso 0 es obligatorio si no hay historias preparadas; si las hay, se empieza en el 1. También se
  puede lanzar en cualquier momento para apuntar ideas, sin cambiar el sprint abierto.
- Los agentes no comparten memoria: se comunican por los ficheros de `docs/`. Los informes de los
  pasos 3, 7 y 8 no se guardan: el humano se los pasa al agente que los necesite.
- Al cerrar, el humano decide qué lecciones de "Qué cambiar en el próximo sprint" pasan aquí.

### Zonas de escritura

Cada agente escribe **solo** en su zona. Lo que no aparece en su fila, no lo toca:

| Quién | Puede escribir en |
|---|---|
| product-owner | `docs/backlog.md`, `docs/sprints/sprint-NN.md` (salvo la sección "Tareas") |
| arquitecto | `docs/spec.md`, sección "Tareas" de `docs/sprints/sprint-NN.md`, `requirements.txt` |
| tester | `tests/` |
| desarrollador | `app/`, `requirements.txt`, `mypy.ini` |
| refactorizador | `app/` |
| qa-tester, criticator | ningún sitio |
| solo el humano | `README.md`, `scripts/`, `AGENTS.md`, `CLAUDE.md`, `.claude/` |

Antes de ejecutar los tests, cada agente mira `db/empleados.json`: si tiene empleados o contratos,
para y avisa al humano, porque los tests podrían borrarlos.

## Reglas generales

- Idioma: código (nombres) y documentación en español, sin tildes ni ñ en identificadores.
- Estilo: el código de `app/` sigue la skill `estilo-codigo`, que es obligatoria.
- Ante una duda, **no la resuelvas inventando**. El `product-owner` pregunta al humano y la historia
  no está preparada hasta resolverla. El `arquitecto` la anota en la sección 9 de `docs/spec.md` con
  la opción más simple como suposición, y el humano decide al aprobar. Los demás paran y avisan.
- No modifiques un test para que pase: si parece incorrecto, para y explícalo. Un test solo cambia si
  antes ha cambiado su CA en la spec, y lo cambia el `tester`.
- Al terminar, cada agente devuelve un informe breve: sprint, qué ha creado o cambiado y el resultado
  de los tests si los ha ejecutado. No da por hecho nada que no haya comprobado.
