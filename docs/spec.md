# SPEC — Directorio de empleados

**Versión:** 0.0
**Estado:** Borrador
**Última actualización:** 2026-12-27

## 1. Objetivo

## 2. Alcance

### Incluido

### Fuera de alcance

## 3. Glosario

| Término | Definición |
|---------|------------|

## 4. Modelo de datos

### Esquemas de la API

| Esquema | Uso | Campos |
|---------|-----|--------|

## 5. Contrato de la API

## 6. Reglas de negocio

## 7. Criterios de aceptación

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|

## 8. Requisitos no funcionales

- Interfaz para pruebas (módulo `app/storage.py`):
  - `storage.RUTA_DB`: ruta del fichero de datos, `db/empleados.json`.
  - `storage.reset()`: reinicia el estado entre tests.
  - `storage.cargar()`: carga inicial de los datos desde `storage.RUTA_DB`.

## 9. Preguntas abiertas

## 10. Historial de cambios

| Versión | Fecha | Cambio | CA afectados |
|---------|-------|--------|--------------|
