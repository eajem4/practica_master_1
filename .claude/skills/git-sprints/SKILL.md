---
name: git-sprints
description: Uso de git en los sprints de este proyecto - ramas, commits, unión a main y etiquetas de cierre. Úsala cuando el humano pregunte cómo empezar, guardar o cerrar un sprint en git.
---

# Git en los sprints

Estas normas son parte de `AGENTS.md` y tienen el mismo valor. Las órdenes que cambian git las
ejecuta el humano: explícaselas, no las lances tú.

- `main` contiene solo sprints terminados y cambios revisados por el humano. No se trabaja
  directamente en ella, salvo para guardar el esqueleto del sprint 0.
- Cada sprint tiene su rama, `sprint-NN`, creada desde `main` actualizada.
- Después de revisar la salida de cada agente que escriba ficheros, el humano hace un commit:
  `Sprint 1: tests en rojo`.
- Al terminar el paso 9, en este orden:
  1. hacer el último commit en la rama;
  2. unir la rama a `main` con un commit de unión, sin *squash*, por *pull request* o con
     `git merge --no-ff sprint-NN`;
  3. etiquetar `main` como `cierre-NN`;
  4. crear la rama del sprint siguiente desde `main`.
- La etiqueta del sprint 0 es `cierre-00`. Los agentes comparan con la etiqueta del sprint anterior
  para saber qué ha cambiado, así que no se mueve ni se borra.
