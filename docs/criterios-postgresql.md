# Sprint 07: guardar los datos en PostgreSQL

Idea del humano para el `product-owner` (historia HU-18) y decisiones técnicas para el `arquitecto`.

## Historia

Como responsable de la API, quiero que los datos se guarden en PostgreSQL y que la conexión se configure
fuera del código, para poder usar un servidor de base de datos sin cambiar el programa.

Las respuestas de la API no cambian, salvo lo que dice el criterio 10. No hay datos antiguos que migrar.

## Criterios de aceptación propuestos

### Datos
1. Los empleados y los contratos se guardan en PostgreSQL, y la API deja de usar el fichero SQLite.
2. Todas las consultas y los cambios responden igual que en el sprint 06: mismos datos, orden, códigos y mensajes.
3. Si paro la API, o PostgreSQL, y los vuelvo a arrancar, los datos siguen ahí.

### Configuración
4. La dirección, el usuario y la contraseña se leen de la variable `DATABASE_URL`, que puede estar en `.env`. Si la
   variable ya existe en el sistema, manda sobre `.env`.
5. Si falta `DATABASE_URL` o está vacía, la API no arranca y el aviso dice qué variable falta.
6. La contraseña no aparece en el código, en git, en los avisos ni en las respuestas.

### Arranque
7. Si la base de datos existe pero no tiene ninguna de las dos tablas, la API las crea vacías. Si ya están, no borra ni
   cambia nada. Si solo hay una, no arranca, avisa y no modifica la base de datos.
8. Si no se puede conectar (servidor parado, contraseña incorrecta o base de datos inexistente), la API no arranca y
   avisa en unos 5 segundos como mucho. La API no crea la base de datos: eso se hace al preparar el entorno.

### Fallos con la API en marcha
9. Si PostgreSQL se para, las peticiones reciben el mismo error 500 que hasta ahora. Cuando vuelve, la API funciona
   sin reiniciarla. Un cambio que falla no deja nada a medias.
10. Un nombre con el carácter nulo (`\u0000`) se rechaza con 422. SQLite lo aceptaba, pero PostgreSQL no puede guardarlo.
11. Si otro programa bloquea las tablas, la petición espera unos 5 segundos y después falla con 500.

### Seguridad de los tests
12. Los tests usan solo la base de datos de `TEST_DATABASE_URL` y nunca la de `DATABASE_URL`. Si su nombre no acaba en
    `_test`, la suite se para antes de borrar nada.

## Decisiones técnicas para la spec

- **Librería:** `psycopg` (versión 3), sin ORM, y `python-dotenv` para leer `.env`.
- **Tipos de las columnas:** ids `BIGINT` (con `INTEGER`, el límite sería mucho menor que el actual), `salario_anual`
  `DOUBLE PRECISION` (`REAL` guarda menos decimales que en SQLite), fechas `DATE`, `activo` y `anulado` `BOOLEAN`, y el
  resto `TEXT`.
- **Id nuevo:** sigue siendo el mayor más 1 (P-49 y las reglas del alta), no `SERIAL` ni `IDENTITY`, que dejan huecos
  cuando un alta falla.
- **Email repetido:** se sigue comprobando en Python. No se añade `UNIQUE`, porque HU-17-C11 admite repetidos ya guardados.
- **Conexiones:** una por operación, que se cierra al terminar, con `connect_timeout=5` y `lock_timeout` de 5 segundos.
- **Interfaz de los tests:** `storage.URL_DB` y `storage.crear_tablas()`. Los tests ponen en `URL_DB` la dirección de
  `TEST_DATABASE_URL`.
- **Un solo proceso de la API**, como hasta ahora: con varios, dos altas a la vez podrían calcular el mismo id.

## Reglas del sprint 06 que hay que sustituir o eliminar

RN-35 a RN-40, P-47 a P-54 y los CA sobre el **fichero** (cortado, con 0 bytes, sin permisos, bloqueado, con el disco
lleno) hablan de SQLite. PostgreSQL gestiona sus propios ficheros, así que la API ya no puede ni debe comprobarlos. El
`arquitecto` decide uno por uno: se elimina, se sustituye por los criterios 7 a 11 o sigue en vigor porque trata de
los datos y no del fichero.

## Fuera de este sprint

Usuarios y permisos en la API, pool de conexiones, varios procesos, migraciones con Alembic, copias de seguridad y
despliegue en un servidor.
