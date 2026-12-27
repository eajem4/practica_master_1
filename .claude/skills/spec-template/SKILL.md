---
name: spec-template
description: Plantilla y reglas para escribir o actualizar docs/spec.md en proyectos Python/FastAPI siguiendo SDD con lanzamientos manuales y añadiendo ficheros de entrada a agentes cuando se considere. Úsala siempre que haya que especificar una funcionalidad nueva, modificar una existente o redactar criterios de aceptación antes de implementar.
---

# Spec Template (SDD · FastAPI)

La spec es la **única fuente de verdad** del proyecto. El desarrollador implementa lo que dice y el QA audita contra ella.
Regla de oro: **el cambio entra siempre por la spec, nunca por el código.**

## Cuándo usar esta skill

- Hay que definir una funcionalidad nueva.
- Un requisito cambia (antes de tocar código).
- La spec actual está incompleta o ambigua y hay que normalizarla.

## Proceso

1. **Lee el contexto**: `docs/spec.md` si existe, `AGENTS.md` / `CLAUDE.md` y las historias del sprint en curso. Especifica solo esas.
2. **Detecta huecos**: si falta información que cambia el contrato (campos, validaciones, códigos de error, permisos, persistencia), no inventes requisitos.
   - Anota la duda en la sección *Preguntas abiertas* con la opción más simple como suposición. El CA que dependa de ella la cita.
   - Si la duda impide escribir el contrato, no escribas el CA y pregunta al usuario.
3. **Escribe o actualiza** `docs/spec.md` siguiendo la plantilla de abajo, sin omitir secciones (si una no aplica, escribe `N/A`). Si ya tiene contenido, edita solo lo que cambia.
4. **Actualiza el historial de cambios** al final de la spec.
5. **Pasa el checklist** final antes de dar la spec por cerrada.

## Reglas de redacción

- Describe **qué** debe hacer el sistema, no **cómo** implementarlo. Nada de código, nombres de funciones internas ni estructura de carpetas (salvo que sea un requisito).
- Lo que sí es contrato y debe ser exacto: rutas, métodos HTTP, nombres y tipos de campos, obligatoriedad, valores por defecto, restricciones, códigos de estado y cuerpos de error.
- Los nombres de campos van en `snake_case` y coinciden exactamente con los del JSON.
- Usa **DEBE** para lo obligatorio y **PUEDE** para lo opcional. Evita "debería", "normalmente", "rápido", "etc.".
- Cada **criterio de aceptación**:
  - tiene un ID único y estable: `CA-01`, `CA-02`… (nunca se reutiliza un ID eliminado);
  - es **atómico** (un solo comportamiento) y **verificable** con un único test de pytest;
  - usa el formato *Dado / Cuando / Entonces* con valores concretos.
- Cubre los casos felices **y** los de error (validación 422, no encontrado 404, conflicto 409, etc.).
- Lo que no se va a hacer se escribe explícitamente en *Fuera de alcance*.

## Plantilla de `docs/spec.md`

````markdown
# SPEC — <Nombre del proyecto / funcionalidad>

**Versión:** 1.0
**Estado:** Borrador | Aprobada
**Última actualización:** AAAA-MM-DD

## 1. Objetivo
Qué problema resuelve y para quién, en 2-4 frases.

## 2. Alcance
### Incluido
- ...
### Fuera de alcance
- ...

## 3. Glosario
| Término | Definición |
|---------|------------|
| ... | ... |

## 4. Modelo de datos
### <Entidad>
| Campo | Tipo | Obligatorio | Por defecto | Restricciones | Descripción |
|-------|------|-------------|-------------|---------------|-------------|
| id | int | Sí (generado) | — | > 0, único | Identificador |
| name | str | Sí | — | 1-100 caracteres | Nombre |
| price | float | Sí | — | > 0 | Precio en euros |
| stock | int | No | 0 | ≥ 0 | Unidades disponibles |

### Esquemas de la API
| Esquema | Uso | Campos |
|---------|-----|--------|
| `<Entidad>Create` | Entrada en POST | name, price, stock |
| `<Entidad>Update` | Entrada en PATCH | todos opcionales |
| `<Entidad>Read` | Salida | id, name, price, stock |

## 5. Contrato de la API
### 5.1 `POST /items` — Crear item
- **Entrada:** `ItemCreate`
- **Respuesta OK:** `201 Created` → `ItemRead`
- **Errores:**
  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 422 | Validación fallida | Formato estándar de FastAPI |
  | 409 | Ya existe un item con ese `name` | `{"detail": "Item already exists"}` |

### 5.2 `GET /items/{item_id}` — Obtener item
...

## 6. Reglas de negocio
- **RN-01:** ...
- **RN-02:** ...

## 7. Criterios de aceptación
| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-01 | POST /items | no existe ningún item | envío `{"name": "Teclado", "price": 25.5}` | recibo 201 y el cuerpo contiene `id`, `name="Teclado"`, `price=25.5`, `stock=0` |
| CA-02 | POST /items | — | envío `{"name": "", "price": 25.5}` | recibo 422 |
| CA-03 | POST /items · RN-01 | existe un item con `name="Teclado"` | envío otro con `name="Teclado"` | recibo 409 con `{"detail": "Item already exists"}` |

## 8. Requisitos no funcionales
- Persistencia: <en memoria / SQLite / ...>
- Autenticación: <N/A / ...>
- Otros: ...

## 9. Preguntas abiertas
- [ ] ...

## 10. Historial de cambios
| Versión | Fecha | Cambio | CA afectados |
|---------|-------|--------|--------------|
| 1.0 | AAAA-MM-DD | Versión inicial | CA-01…CA-03 |
````

## Checklist antes de cerrar la spec

- [ ] Todas las secciones existen (con `N/A` si no aplica).
- [ ] Cada endpoint tiene método, ruta, entrada, respuesta OK con código y tabla de errores.
- [ ] Cada campo tiene tipo, obligatoriedad, valor por defecto y restricciones.
- [ ] Cada endpoint y cada regla de negocio está cubierto por al menos un CA.
- [ ] Hay CA para los casos de error, no solo para el caso feliz.
- [ ] Cada CA es atómico, usa valores concretos y se puede verificar con un solo test.
- [ ] No hay términos vagos ("rápido", "adecuado", "etc.", "debería").
- [ ] No hay detalles de implementación que no sean contrato.
- [ ] Las dudas sin resolver están en *Preguntas abiertas*, con su suposición, y los CA que dependen de ellas las citan.
- [ ] El historial de cambios está actualizado y los IDs de CA eliminados no se han reutilizado.
