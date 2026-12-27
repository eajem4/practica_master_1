# Actividad 1 (módulo 2). Directorio de empleados y contratos con FastAPI

## Contexto

Vas a desarrollar una API REST en Python 3.13 o 3.14 con FastAPI que
administre un directorio de empleados de una empresa y los contratos
laborales asociados a cada uno. Es un caso práctico distinto al proyecto
integrador del programa (gestor de tareas) y está pensado para que
ejercites de forma aislada el diseño de una API REST estructurada en
varios archivos, los modelos Pydantic y las pruebas con pytest.

## Objetivos

- Diseñar una API REST con FastAPI organizada en múltiples archivos
  (*routers,* modelos, almacenamiento).

- Modelar empleados y contratos laborales con Pydantic, incluyendo
  validaciones y enumeraciones.

- Persistir los datos en un fichero empleados.json (lectura y escritura)

- Implementar *endpoints* CRUD para empleados y *endpoints* específicos
  para gestionar sus contratos.

- Cubrir el código con pruebas unitarias usando pytest y TestClient de
  FastAPI.

## Enunciado

Crea un proyecto Python 3.13 o 3.14 que exponga una API REST con FastAPI
y persistencia en JSON. La estructura recomendada es:

- main.py: arranque de FastAPI y registro de *routers*.

- models.py: modelos Pydantic Empleado, Contrato y enums de cargo y tipo
  de contrato.

- *routers*/empleados.py: *endpoints* de empleados.

- *routers*/contratos.py: *endpoints* de contratos asociados a cada
  empleado.

- storage.py: funciones de carga y guardado contra empleados.json.

- tests/test_empleados.py y tests/test_contratos.py: pruebas con pytest
  y TestClient.

## Pautas de elaboración

Modela empleado con al menos los campos id (entero o UUID), nombre,
email, cargo (enum: desarrollador, analista, *manager*, soporte) y
activo (bool). Modela contrato con id_contrato, id_empleado,
fecha_inicio, fecha_fin, salario_anual (float) y tipo (enum: indefinido,
temporal, prácticas).

Implementa los siguientes *endpoints* REST:

- POST /empleados: alta de empleado. Devuelve 201.

- GET /empleados: listado. Permite filtrar por cargo o por activo con
  query params.

- GET /empleados/{id}: detalle. Devuelve 404 si no existe.

- PUT /empleados/{id}: actualización.

- DELETE /empleados/{id}: baja lógica (poner activo=False).

- POST /empleados/{id}/contratos: registrar un contrato para un
  empleado.

- GET /empleados/{id}/contratos: listar contratos del empleado, con
  filtro vencidos=true.

Configura el almacenamiento para que cada operación de escritura
persista en empleados.json (carga al iniciar, guarda tras cada cambio).

Escribe al menos cuatro pruebas con pytest que cubran: alta correcta de
empleado, validación rechazada (email inválido o cargo no permitido),
listado con filtros, y registro de contrato asociado a un empleado
existente.

## Criterios de evaluación

Especifica los criterios con los que medir los resultados obtenidos por
el estudiante con la herramienta de la rúbrica.

| Directorio de empleados y contratos con FastAPI | Descripción |
| :---: | :---: |
| Criterio 1. Modelo Empleado con FastAPI/Pydantic | El modelo Empleado existe con los campos id, nombre, email, cargo (enum) y activo, y rechaza email inválido y cargo fuera del enum. |
| Criterio 2. Modelo Contrato y relación con Empleado | El modelo Contrato existe con id_contrato, id_empleado, fecha_inicio, fecha_fin, salario_anual y tipo (enum), y se asocia a un empleado existente. |
| Criterio 3. Endpoints CRUD de empleados | Existen y funcionan los cinco *endpoints:* POST, GET lista, GET por id, PUT, DELETE. POST devuelve 201, GET por id inexistente devuelve 404. |
| Criterio 4. Endpoints de contratos | Existen POST /empleados/{id}/contratos y GET /empleados/{id}/contratos con filtro vencidos=true. Ambos funcionan contra un empleado real. |
| Criterio 5. Pruebas con pytest | Existen al menos cuatro pruebas con pytest y TestClient: alta correcta, validación rechazada, listado con filtros y registro de contrato. Todas pasan al ejecutar pytest. |
