---
name: arquitectura-skill
description: Genera la estructura de carpetas y el esqueleto vacío de un proyecto Python/FastAPI NUEVO que se va a desarrollar por sprints. La lanza el humano una sola vez, antes del sprint 1. No sirve para un proyecto que ya tiene código.
disable-model-invocation: true
---

# Antes de empezar: solo para proyectos nuevos

Comprueba si existe `app/main.py` o `docs/spec.md`. **Si existe alguno, para y avisa: no crees,
vacíes ni sobrescribas ningún fichero.** El esqueleto dejaría el proyecto sin código y sin spec.

Pide al humano, si no los ha dado:

- el nombre del proyecto;
- los recursos principales (por ejemplo, `empleados` y `contratos`);
- el nombre del fichero de datos.

# Estructura

`<recurso>` y `<datos>` se sustituyen por los nombres reales.

```text
├── AGENTS.md                 # lo aporta el humano
├── CLAUDE.md                 # lo aporta el humano
├── .claude/                  # agentes y skills: los aporta el humano
├── .gitignore                # CREAR
├── requirements.txt          # CREAR
├── docs/
│   ├── <enunciado>.md        # lo aporta el humano, si lo hay
│   ├── spec.md               # CREAR: plantilla sin rellenar
│   ├── backlog.md            # después: product-owner, modo backlog
│   └── sprints/
│       └── sprint-NN.md      # después: product-owner, modo planificar
├── db/
│   └── <datos>.json          # CREAR: estado vacío
├── app/
│   ├── __init__.py           # CREAR: vacío
│   ├── main.py               # CREAR: solo la app, sin rutas
│   ├── models.py             # después: desarrollador
│   ├── storage.py            # CREAR: RUTA_DB, reset() y cargar() vacías
│   └── routers/
│       ├── __init__.py       # CREAR: vacío
│       └── <recurso>.py      # después: desarrollador
└── tests/
    ├── __init__.py           # CREAR: vacío
    ├── conftest.py           # después: tester
    └── test_<recurso>.py     # después: tester
```

# Qué creas

Solo los ficheros marcados con CREAR. Es lo mínimo para que los tests puedan **importar** el
proyecto y fallar por la razón correcta (una aserción), no por un `ImportError`:

- `app/__init__.py`, `app/routers/__init__.py` y `tests/__init__.py` vacíos;
- `app/main.py` con únicamente `app = FastAPI(title=...)`, sin rutas;
- `app/storage.py` con `RUTA_DB = Path("db/<datos>.json")` y las funciones `reset()` y `cargar()`,
  ambas con cuerpo `pass`. Los tests usan `reset()` para reiniciar el estado y `cargar()` para
  probar la carga inicial;
- `db/<datos>.json` con una lista vacía por recurso, no un fichero de 0 bytes, que no es JSON
  válido. Por ejemplo: `{"empleados": [], "contratos": []}`;
- `docs/spec.md` con los títulos de la plantilla de la skill `spec-template`, versión 0.0, estado
  `Borrador` y las secciones sin rellenar, salvo la 8, que recoge la interfaz para pruebas:
  `storage.RUTA_DB`, `storage.reset()` y `storage.cargar()`. El arquitecto necesita que exista,
  porque solo edita;
- `requirements.txt` con las dependencias que indica `AGENTS.md`, sin versiones;
- `.gitignore` con `.venv/`, `__pycache__/`, `.pytest_cache/` y `.mypy_cache/`.

Nada más: ni modelos, ni endpoints, ni tests, ni lógica en `reset()` o `cargar()`. **Tampoco crees el
backlog ni los sprints**: dependen de lo que quiera el humano y son trabajo del `product-owner`.

# Cómo terminas

Devuelve la lista de ficheros creados y estos pasos para el humano:

1. Crear el entorno e instalar `requirements.txt`.
2. Hacer el primer commit en `main` y etiquetarlo como `cierre-00`: es el sprint 0, y los agentes
   comparan con esa etiqueta.
3. Crear la rama `sprint-01` y lanzar el `product-owner` en modo `backlog`.
