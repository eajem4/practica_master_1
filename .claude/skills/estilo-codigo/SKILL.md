---
name: estilo-codigo
description: Estilo del código de app/ en este proyecto, por fases (desarrollo y refactor). Úsala siempre que se escriba, refactorice o revise código Python de app/.
---

# Estilo de código

Estas normas son parte de `AGENTS.md` y tienen el mismo valor. Se aplican a todo `app/`.

## Fase de desarrollo (desarrollador)

El código de esta fase es sencillo a propósito y no está pensado para producción: el
`refactorizador` lo termina después. El detalle está en `desarrollador.md`.

- El estilo sencillo se aplica **solo a las funciones y clases nuevas**. Al modificar código ya
  refactorizado se conservan sus tipos, docstrings, `Annotated` y `response_model`.
- Los endpoints llevan `response_model` y `status_code` desde esta fase.

## Fase de refactor (refactorizador, estándar final)

- Alcance: los ficheros de `app/` que ha cambiado el sprint, según
  `git diff --name-only cierre-<sprint anterior> -- app`. Al terminar, todo `app/` cumple estas
  reglas.
- Type hints completos en todo `app/`: parámetros, retornos, variables de módulo y auxiliares.
- Sintaxis moderna: `X | None`, `list[int]`, `dict[int, Empleado]` (nada de `typing.List`/`Optional`).
- Parámetros de endpoints con `Annotated[...]` y `Query()`/`Path()` cuando aporten validación o
  descripción.
- `status_code` con las constantes de `fastapi.status`.
- Docstrings estilo Google, **en español**, en módulos, clases y funciones públicas.
- `mypy app` sin errores.
- Longitud máxima de línea: 79 caracteres en todo `app/`, incluidos docstrings y comentarios.
- El comportamiento observable **no cambia**: mismos endpoints, mismos códigos, mismo JSON.
