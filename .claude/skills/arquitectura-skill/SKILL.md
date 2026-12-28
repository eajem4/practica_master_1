---
name: arquitectura-skill
description: Generates the folder structure and the empty skeleton of a NEW Python/FastAPI project that will be developed in sprints. The human launches it only once, before sprint 1. It is not for a project that already has code.
disable-model-invocation: true
---

# Before you start: only for new projects

Check whether `app/main.py` or `docs/spec.md` exists. **If either exists, stop and say so: do not
create, empty or overwrite any file.** The skeleton would leave the project without code and without a
spec.

These instructions are in English, but the project is in Spanish: file names, code names, texts and
your reply to the human are in Spanish, without accents or ñ in identifiers.

Ask the human, if not already given, for:

- the name of the project;
- the main resources (for example, `empleados` and `contratos`);
- the name of the PostgreSQL database.

# Structure

`<recurso>` and `<base>` are replaced with the real names.

```text
├── AGENTS.md                 # provided by the human
├── CLAUDE.md                 # provided by the human
├── .claude/                  # agents and skills: provided by the human
├── .env                      # created by the human from .env.example; never in git
├── .env.example              # CREATE
├── .gitignore                # CREATE
├── requirements.txt          # CREATE
├── docs/
│   ├── <enunciado>.md        # the assignment, provided by the human, if there is one
│   ├── spec.md               # CREATE: template not filled in
│   ├── backlog.md            # later: product-owner, backlog mode
│   └── sprints/
│       └── sprint-NN.md      # later: product-owner, planificar mode
├── app/
│   ├── __init__.py           # CREATE: empty
│   ├── main.py               # CREATE: only the app, no routes
│   ├── models.py             # later: desarrollador
│   ├── storage.py            # CREATE: URL_DB and empty crear_tablas()
│   └── routers/
│       ├── __init__.py       # CREATE: empty
│       └── <recurso>.py      # later: desarrollador
└── tests/
    ├── __init__.py           # CREATE: empty
    ├── conftest.py           # later: tester
    └── test_<recurso>.py     # later: tester
```

# What you create

Only the files marked CREATE. It is the minimum needed for the tests to be able to **import** the
project and fail for the right reason (an assertion), not because of an `ImportError`:

- empty `app/__init__.py`, `app/routers/__init__.py` and `tests/__init__.py`;
- `app/main.py` with only `app = FastAPI(title=...)`, without routes;
- `app/storage.py` with `URL_DB = ""` and the function `crear_tablas()`, with `pass` as its body. Reading
  `DATABASE_URL` belongs to sprint 1. The tests give `URL_DB` the value of `TEST_DATABASE_URL` and use
  `crear_tablas()` to prepare the tables;
- `.env.example` with `DATABASE_URL=postgresql://usuario:cambiame@127.0.0.1:5432/<base>` and
  `TEST_DATABASE_URL`, the same with `<base>_test`. Never write a real password or create `.env`;
- `docs/spec.md` with the titles of the `spec-template` skill's template, in Spanish, version 0.0, state
  `Borrador` and the sections not filled in, except section 8, which records the testing interface:
  `storage.URL_DB` and `storage.crear_tablas()`. The arquitecto needs it to exist, because it only edits;
- `requirements.txt` with the dependencies listed in `AGENTS.md`, without versions;
- `.gitignore` with `.venv/`, `__pycache__/`, `.pytest_cache/`, `.mypy_cache/` and `.env`.

Nothing else: no models, no endpoints, no tests, no tables, no logic in `crear_tablas()`. **Do not create the
backlog or the sprints either**: they depend on what the human wants and are the `product-owner`'s job.

# How you finish

Return the list of files created and these steps for the human:

1. Create the environment, install `requirements.txt`, create the two databases in PostgreSQL and copy
   `.env.example` to `.env` with the real password.
2. Make the first commit on `main` and tag it as `cierre-00`: it is sprint 0, and the agents compare
   against that tag.
3. Create the `sprint-01` branch and launch the `product-owner` in `backlog` mode.
