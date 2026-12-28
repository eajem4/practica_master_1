"""Base de datos: arranque, conexión y fallos con la API en marcha (sprints 6 y 7)."""

import os
import traceback
from uuid import uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient

from app import storage
from app.main import app
from tests.utilidades import (
    ALTA_EVA,
    ANA,
    COLUMNAS,
    CONTRATO_ANULADO,
    CONTRATO_NO_ENCONTRADO,
    CUATRO_CONTRATOS,
    DOCE_PETICIONES,
    EMAIL_REPETIDO,
    EMPLEADO_DE_BAJA,
    LUIS,
    MARTA,
    NO_ENCONTRADO,
    NO_SE_PUEDE_CONECTAR,
    NO_SE_PUEDE_CREAR,
    NO_SE_PUEDE_LEER,
    PRACTICAS_ANA,
    TEMPORAL_ANA,
    TEMPORAL_MARTA,
    TRES_EMPLEADOS,
    anular_contrato,
    api_con_contratos,
    borrar_tablas,
    cambiar_base,
    comprobar_422_de_un_parametro,
    comprobar_500,
    comprobar_base_danada,
    comprobar_duracion,
    comprobar_empleado,
    comprobar_listado,
    comprobar_no_arranca,
    comprobar_no_guarda_nada,
    conexion_que_se_corta,
    crear_tablas_sin_restricciones,
    dar_de_alta,
    datos_actualizacion,
    datos_alta,
    datos_contrato,
    enviar_actualizacion,
    enviar_contrato,
    enviar_correccion,
    escribir_datos,
    escribir_empleados,
    guardado_que_falla,
    leer_columnas,
    leer_contenido,
    leer_datos,
    nombre_de_la_base,
    postgresql_parado,
    registrar_contrato,
    servidores_mudos,
    tablas_bloqueadas,
    url_con_otra_clave,
    url_de_los_tests,
    url_de_solo_lectura,
)

EVA_CON_ID_4 = ALTA_EVA | {"id": 4, "activo": True}
BASE_VACIA = {"empleados": [], "contratos": []}

BORRAR_CONTRATOS = "DROP TABLE contratos"
SALARIO_CERO = "UPDATE contratos SET salario_anual = 0 WHERE id_contrato = 1"
LUIS_SIN_EMAIL = "UPDATE empleados SET email = NULL WHERE id = 2"
LUIS_DIRECTOR = "UPDATE empleados SET cargo = 'director' WHERE id = 2"

ANA_MANAGER = ANA | {"cargo": "manager"}


def casos(*nombres):
    """Esas peticiones de "las doce peticiones", como casos de `parametrize`."""
    return [pytest.param(DOCE_PETICIONES[nombre], id=nombre) for nombre in nombres]


TRES_PETICIONES = [
    *casos("listar-empleados"),
    pytest.param(lambda cliente: cliente.get("/empleados/4"), id="consultar-empleado-4"),
    *casos("alta"),
]


# --- la base de datos de los tests ---


def test_ca333_la_suite_usa_la_base_de_los_tests():
    # Se comparan fuera del `assert`, para que un fallo no muestre las direcciones.
    es_la_de_los_tests = storage.URL_DB == os.environ["TEST_DATABASE_URL"]
    assert es_la_de_los_tests, "storage.URL_DB no es la dirección de TEST_DATABASE_URL"

    with psycopg.connect(storage.URL_DB, connect_timeout=5) as conexion:
        nombre = conexion.execute("SELECT current_database()").fetchone()[0]
    assert nombre.endswith("_test")


# --- conexión al arrancar ---


@pytest.mark.parametrize("causa", ["parado", "contrasena-incorrecta", "base-inexistente"])
def test_ca320_sin_conexion_no_arranca(monkeypatch, causa):
    if causa == "parado":
        with postgresql_parado(), comprobar_duracion(0, 8):
            comprobar_no_arranca(OSError, NO_SE_PUEDE_CONECTAR)
        return
    if causa == "contrasena-incorrecta":
        url = url_con_otra_clave(f"incorrecta-{uuid4().hex}")
    else:
        url = url_de_los_tests(dbname=f"no_existe_{uuid4().hex}_test")
    monkeypatch.setattr(storage, "URL_DB", url)

    with comprobar_duracion(0, 8):
        comprobar_no_arranca(OSError, NO_SE_PUEDE_CONECTAR)


@pytest.mark.parametrize(
    ("cuantos", "opciones"),
    [
        pytest.param(1, "", id="sin-opciones"),
        pytest.param(1, "?connect_timeout=60", id="connect-timeout-60"),
        pytest.param(2, "", id="dos-servidores"),
    ],
)
def test_ca321_servidor_que_no_contesta_no_deja_arrancar(monkeypatch, cuantos, opciones):
    with servidores_mudos(cuantos) as puertos:
        servidores = ",".join(f"127.0.0.1:{puerto}" for puerto in puertos)
        url = f"postgresql://usuario:clave-inventada@{servidores}/directorio{opciones}"
        monkeypatch.setattr(storage, "URL_DB", url)

        with comprobar_duracion(0, 8):
            comprobar_no_arranca(OSError, NO_SE_PUEDE_CONECTAR)


@pytest.mark.parametrize("causa", ["rechazada", "mal-escrita"])
def test_ca322_el_error_de_conexion_no_muestra_la_contrasena(monkeypatch, causa):
    if causa == "rechazada":
        url = url_con_otra_clave("clave-inventada")
    else:
        url = "postgresql://usuario:clave-inventada%zz@127.0.0.1:5432/directorio"
    monkeypatch.setattr(storage, "URL_DB", url)

    error = comprobar_no_arranca(OSError, NO_SE_PUEDE_CONECTAR)

    assert "clave-inventada" not in "".join(traceback.format_exception(error))


# --- creación de las tablas ---


def test_ca281_arranque_crea_las_tablas_vacias():
    borrar_tablas()

    with TestClient(app):
        assert leer_datos() == BASE_VACIA


@pytest.mark.parametrize("causa", ["solo-lectura", "tipo-contratos"])
def test_ca284_sin_poder_crear_las_tablas_no_arranca(monkeypatch, causa):
    borrar_tablas()
    if causa == "solo-lectura":
        monkeypatch.setattr(storage, "URL_DB", url_de_solo_lectura())
    else:
        cambiar_base("CREATE TYPE contratos AS ENUM ('uno')")

    comprobar_no_arranca(OSError, f"{NO_SE_PUEDE_CREAR}: {nombre_de_la_base()}")

    assert leer_columnas().keys().isdisjoint(COLUMNAS)


def test_ca324_crear_tablas_usa_las_columnas_de_la_spec():
    borrar_tablas()

    storage.crear_tablas()

    tablas = leer_columnas()
    assert tablas.keys() == COLUMNAS.keys()
    for tabla, columnas in COLUMNAS.items():
        assert sorted(tablas[tabla]) == sorted(
            (nombre, tipo, "YES" if nombre == "fecha_fin" else "NO")
            for nombre, tipo in columnas.items()
        )


def test_ca325_crear_tablas_crea_la_que_falta_sin_borrar_datos():
    escribir_empleados(ANA)
    cambiar_base(BORRAR_CONTRATOS)

    storage.crear_tablas()

    assert leer_datos() == {"empleados": [ANA], "contratos": []}


# --- arranque con las tablas ya creadas ---


def test_ca323_arrancar_y_parar_no_cambia_nada():
    escribir_datos(TRES_EMPLEADOS, CUATRO_CONTRATOS)
    contenido_antes = leer_contenido()

    with TestClient(app):
        pass

    assert leer_contenido() == contenido_antes


def test_ca334_columna_de_otro_tipo_sin_filas_no_impide_arrancar():
    borrar_tablas()
    crear_tablas_sin_restricciones()
    cambiar_base(
        "ALTER TABLE empleados ALTER COLUMN activo TYPE INTEGER USING activo::integer"
    )

    with TestClient(app) as cliente:
        comprobar_listado(cliente.get("/empleados"), [])


@pytest.mark.parametrize(
    ("empleados", "tabla"),
    [
        pytest.param([ANA], "contratos", id="sin-contratos"),
        pytest.param([], "empleados", id="sin-empleados"),
    ],
)
def test_ca282_arranque_sin_una_de_las_tablas(empleados, tabla):
    escribir_empleados(*empleados)
    cambiar_base(f"DROP TABLE {tabla} CASCADE")

    comprobar_base_danada()


def test_ca283_arranque_admite_un_email_repetido():
    luis = LUIS | {"email": "ana@empresa.com"}
    escribir_empleados(ANA, luis)

    with TestClient(app) as cliente:
        comprobar_listado(cliente.get("/empleados"), [ANA, luis])


def test_ca286_tablas_bloqueadas_impiden_arrancar():
    escribir_empleados(ANA)
    contenido_antes = leer_contenido()

    with tablas_bloqueadas():
        comprobar_no_arranca(OSError, f"{NO_SE_PUEDE_LEER}: {nombre_de_la_base()}")

    assert leer_contenido() == contenido_antes


def test_ca314_bloqueo_que_termina_durante_el_arranque():
    escribir_empleados(ANA)

    with tablas_bloqueadas(segundos=1):
        with TestClient(app) as cliente:
            comprobar_empleado(cliente.get("/empleados/1"), ANA)


# --- guardado ---


def test_ca290_los_datos_quedan_en_la_base_y_no_en_ficheros(tmp_path, monkeypatch):
    borrar_tablas()
    monkeypatch.chdir(tmp_path)

    with TestClient(app) as cliente:
        dar_de_alta(cliente, datos_alta(ANA))
        registrar_contrato(cliente, TEMPORAL_ANA)

        assert leer_datos() == {"empleados": [ANA], "contratos": [TEMPORAL_ANA]}
        assert list(tmp_path.iterdir()) == []


def test_ca291_guardado_fallido_no_deja_nada_al_volver_a_arrancar():
    with api_con_contratos(*CUATRO_CONTRATOS) as cliente:
        with guardado_que_falla():
            comprobar_500(cliente.post("/empleados", json=ALTA_EVA))

    with TestClient(app) as cliente:
        comprobar_listado(cliente.get("/empleados"), TRES_EMPLEADOS)


def test_ca328_conexion_cortada_al_guardar_no_deja_nada_a_medias(cliente_con_contratos):
    contenido_antes = leer_contenido()

    with conexion_que_se_corta():
        comprobar_500(cliente_con_contratos.post("/empleados", json=ALTA_EVA))

    assert leer_contenido() == contenido_antes
    assert dar_de_alta(cliente_con_contratos, ALTA_EVA)["id"] == 4


# --- la base de datos no se puede leer con la API en marcha ---


@pytest.mark.parametrize("peticion", casos(*DOCE_PETICIONES))
def test_ca292_postgresql_parado_da_500_y_no_cambia_nada(cliente_con_contratos, peticion):
    contenido_antes = leer_contenido()

    with postgresql_parado():
        comprobar_500(peticion(cliente_con_contratos))

    assert leer_contenido() == contenido_antes


@pytest.mark.parametrize("peticion", TRES_PETICIONES)
def test_ca295_tablas_bloqueadas_dan_500_y_no_se_toca(cliente_con_contratos, peticion):
    contenido_antes = leer_contenido()

    with tablas_bloqueadas():
        comprobar_500(peticion(cliente_con_contratos))

    assert leer_contenido() == contenido_antes


@pytest.mark.parametrize(
    "impedir_la_lectura",
    [
        pytest.param(tablas_bloqueadas, id="ca297-bloqueo"),
        pytest.param(postgresql_parado, id="ca327-parado"),
    ],
)
def test_ca297_327_se_sigue_trabajando_al_recuperar_la_base(
    cliente_con_contratos, impedir_la_lectura
):
    with impedir_la_lectura():
        comprobar_500(cliente_con_contratos.get("/empleados"))

    comprobar_listado(cliente_con_contratos.get("/empleados"), TRES_EMPLEADOS)
    assert dar_de_alta(cliente_con_contratos, ALTA_EVA)["id"] == 4


@pytest.mark.parametrize(
    "opciones",
    [
        pytest.param(None, id="direccion-tal-cual"),
        pytest.param("-c lock_timeout=60000", id="lock-timeout-60"),
    ],
)
def test_ca326_la_espera_ante_un_bloqueo_es_de_unos_5_segundos(
    cliente_con_contratos, monkeypatch, opciones
):
    if opciones is not None:
        monkeypatch.setattr(storage, "URL_DB", url_de_los_tests(opciones=opciones))

    with tablas_bloqueadas(), comprobar_duracion(4, 8):
        comprobar_500(cliente_con_contratos.get("/empleados"))


@pytest.mark.parametrize(
    ("modo", "peticion", "codigo", "cuerpo"),
    [
        pytest.param(
            "ACCESS EXCLUSIVE",
            DOCE_PETICIONES["listar-empleados"],
            200,
            TRES_EMPLEADOS,
            id="consulta",
        ),
        pytest.param(
            "ACCESS EXCLUSIVE", DOCE_PETICIONES["alta"], 201, EVA_CON_ID_4, id="alta"
        ),
        pytest.param(
            "EXCLUSIVE",
            DOCE_PETICIONES["alta"],
            201,
            EVA_CON_ID_4,
            id="alta-bloqueado-solo-para-escribir",
        ),
    ],
)
def test_ca313_bloqueo_que_termina_durante_la_peticion(
    cliente_con_contratos, modo, peticion, codigo, cuerpo
):
    with tablas_bloqueadas(modo, segundos=1):
        respuesta = peticion(cliente_con_contratos)

    assert respuesta.status_code == codigo, respuesta.text
    assert respuesta.json() == cuerpo


def test_ca301_consulta_no_valida_prevalece_sobre_postgresql_parado(
    cliente_con_contratos,
):
    with postgresql_parado():
        respuesta = cliente_con_contratos.get("/empleados", params={"cargo": "director"})

    comprobar_422_de_un_parametro(respuesta, "cargo")


# --- la base de datos se puede leer, pero no escribir ---


def comprobar_que_solo_fallan_los_cambios():
    """La API arranca y responde a la consulta, pero no puede guardar el alta."""
    with TestClient(app, raise_server_exceptions=False) as cliente:
        comprobar_listado(cliente.get("/empleados"), TRES_EMPLEADOS)
        comprobar_500(cliente.post("/empleados", json=ALTA_EVA))


def test_ca299_bloqueo_solo_para_escribir_desde_antes_de_arrancar():
    escribir_datos(TRES_EMPLEADOS, CUATRO_CONTRATOS)
    contenido_antes = leer_contenido()

    with tablas_bloqueadas("EXCLUSIVE"):
        comprobar_que_solo_fallan_los_cambios()

    assert leer_contenido() == contenido_antes


def test_ca300_solo_lectura_desde_antes_de_arrancar(monkeypatch):
    escribir_datos(TRES_EMPLEADOS, CUATRO_CONTRATOS)
    contenido_antes = leer_contenido()
    monkeypatch.setattr(storage, "URL_DB", url_de_solo_lectura())

    comprobar_que_solo_fallan_los_cambios()

    assert leer_contenido() == contenido_antes


@pytest.mark.parametrize(
    ("peticion", "cuerpo"),
    [
        pytest.param(
            lambda cliente: enviar_actualizacion(cliente, 4, ALTA_EVA | {"activo": True}),
            NO_ENCONTRADO,
            id="actualizar-empleado",
        ),
        pytest.param(
            lambda cliente: cliente.delete("/empleados/4"), NO_ENCONTRADO, id="baja"
        ),
        pytest.param(
            lambda cliente: enviar_contrato(cliente, 4, datos_contrato(TEMPORAL_ANA)),
            NO_ENCONTRADO,
            id="registrar-contrato",
        ),
        pytest.param(
            lambda cliente: enviar_correccion(cliente, 5, datos_contrato(TEMPORAL_ANA)),
            CONTRATO_NO_ENCONTRADO,
            id="corregir-contrato",
        ),
        pytest.param(
            lambda cliente: cliente.delete("/contratos/5"),
            CONTRATO_NO_ENCONTRADO,
            id="anular-contrato",
        ),
    ],
)
def test_ca311_el_404_prevalece_si_no_se_puede_escribir(
    cliente_con_contratos, peticion, cuerpo
):
    with tablas_bloqueadas("EXCLUSIVE"):
        respuesta = peticion(cliente_con_contratos)

    assert respuesta.status_code == 404, respuesta.text
    assert respuesta.json() == cuerpo


@pytest.mark.parametrize(
    ("peticion", "cuerpo"),
    [
        pytest.param(
            lambda cliente: cliente.post(
                "/empleados", json=ALTA_EVA | {"email": "ana@empresa.com"}
            ),
            EMAIL_REPETIDO,
            id="alta",
        ),
        pytest.param(
            lambda cliente: enviar_actualizacion(
                cliente, 1, datos_actualizacion(ANA, email="luis@empresa.com")
            ),
            EMAIL_REPETIDO,
            id="actualizar-empleado",
        ),
        pytest.param(
            lambda cliente: enviar_contrato(cliente, 3, datos_contrato(TEMPORAL_MARTA)),
            EMPLEADO_DE_BAJA,
            id="registrar-contrato",
        ),
        pytest.param(
            lambda cliente: enviar_correccion(cliente, 1, datos_contrato(TEMPORAL_ANA)),
            CONTRATO_ANULADO,
            id="corregir-contrato",
        ),
    ],
)
def test_ca312_el_409_prevalece_si_no_se_puede_escribir(
    cliente_con_contratos, peticion, cuerpo
):
    anular_contrato(cliente_con_contratos, TEMPORAL_ANA)

    with tablas_bloqueadas("EXCLUSIVE"):
        respuesta = peticion(cliente_con_contratos)

    assert respuesta.status_code == 409, respuesta.text
    assert respuesta.json() == cuerpo


# --- daño en los datos con la API en marcha ---


@pytest.mark.parametrize(
    "peticion",
    casos(
        "consultar-contrato",
        "listar-contratos",
        "contratos-por-fin",
        "solapados",
        "corregir-contrato",
        "anular-contrato",
    ),
)
@pytest.mark.parametrize(
    "dano",
    [
        pytest.param(BORRAR_CONTRATOS, id="sin-tabla-contratos"),
        pytest.param(SALARIO_CERO, id="salario-0"),
    ],
)
def test_ca294_dano_en_los_contratos_que_se_piden_da_500(
    cliente_sin_restricciones, dano, peticion
):
    cambiar_base(dano)
    contenido_antes = leer_contenido()

    comprobar_500(peticion(cliente_sin_restricciones))

    assert leer_contenido() == contenido_antes


@pytest.mark.parametrize(
    "dano",
    [
        pytest.param(BORRAR_CONTRATOS, id="sin-tabla-contratos"),
        pytest.param(SALARIO_CERO, id="salario-0"),
    ],
)
def test_ca306_dano_en_los_contratos_no_impide_listar_empleados(
    cliente_sin_restricciones, dano
):
    cambiar_base(dano)

    comprobar_listado(cliente_sin_restricciones.get("/empleados"), TRES_EMPLEADOS)


def test_ca307_dano_en_un_contrato_no_impide_un_alta(cliente_sin_restricciones):
    cambiar_base(SALARIO_CERO)

    assert dar_de_alta(cliente_sin_restricciones, ALTA_EVA)["id"] == 4

    contenido = leer_datos()
    assert contenido["empleados"] == [ANA, LUIS, MARTA, EVA_CON_ID_4]
    assert contenido["contratos"][0] == TEMPORAL_ANA | {"salario_anual": 0}


def test_ca308_dano_en_un_contrato_se_detecta_al_volver_a_arrancar():
    with api_con_contratos(*CUATRO_CONTRATOS, sin_restricciones=True) as cliente:
        cambiar_base(SALARIO_CERO)
        dar_de_alta(cliente, ALTA_EVA)

    comprobar_base_danada()


@pytest.mark.parametrize(
    "peticion",
    [
        *casos("listar-empleados"),
        pytest.param(
            lambda cliente: cliente.get("/empleados", params={"cargo": "desarrollador"}),
            id="listar-por-cargo",
        ),
        pytest.param(lambda cliente: cliente.get("/empleados/2"), id="consultar-empleado"),
        *casos("alta", "actualizar-empleado"),
    ],
)
def test_ca309_email_que_falta_da_500_a_quien_lo_necesita(
    cliente_sin_restricciones, peticion
):
    cambiar_base(LUIS_SIN_EMAIL)
    contenido_antes = leer_contenido()

    comprobar_500(peticion(cliente_sin_restricciones))

    assert leer_contenido() == contenido_antes


@pytest.mark.parametrize(
    ("peticion", "codigo", "cuerpo"),
    [
        pytest.param(
            DOCE_PETICIONES["consultar-empleado"], 200, ANA, id="consultar-empleado"
        ),
        pytest.param(DOCE_PETICIONES["alta"], 201, EVA_CON_ID_4, id="alta"),
        pytest.param(
            DOCE_PETICIONES["actualizar-empleado"],
            200,
            ANA_MANAGER,
            id="actualizar-empleado",
        ),
    ],
)
def test_ca310_cargo_no_valido_de_otro_empleado_no_afecta(
    cliente_sin_restricciones, peticion, codigo, cuerpo
):
    cambiar_base(LUIS_DIRECTOR)

    respuesta = peticion(cliente_sin_restricciones)

    assert respuesta.status_code == codigo, respuesta.text
    assert respuesta.json() == cuerpo


# --- las respuestas no cambian con PostgreSQL ---

# No cabe en un `BIGINT`, de 64 bits.
ID_ENORME = 99999999999999999999
# El mayor entero que admite un `BIGINT`.
ID_MAXIMO = 9223372036854775807


@pytest.mark.parametrize(
    ("peticion", "cuerpo"),
    [
        pytest.param(
            lambda cliente: cliente.get(f"/empleados/{ID_ENORME}"),
            NO_ENCONTRADO,
            id="ca302-consultar-empleado",
        ),
        pytest.param(
            lambda cliente: enviar_actualizacion(
                cliente, ID_ENORME, ALTA_EVA | {"activo": True}
            ),
            NO_ENCONTRADO,
            id="ca302-actualizar-empleado",
        ),
        pytest.param(
            lambda cliente: cliente.delete(f"/empleados/{ID_ENORME}"),
            NO_ENCONTRADO,
            id="ca302-baja",
        ),
        pytest.param(
            lambda cliente: cliente.get(f"/empleados/{ID_ENORME}/contratos"),
            NO_ENCONTRADO,
            id="ca302-listar-contratos",
        ),
        pytest.param(
            lambda cliente: enviar_contrato(
                cliente, ID_ENORME, datos_contrato(TEMPORAL_ANA)
            ),
            NO_ENCONTRADO,
            id="ca302-registrar-contrato",
        ),
        pytest.param(
            lambda cliente: cliente.get(f"/contratos/{ID_ENORME}"),
            CONTRATO_NO_ENCONTRADO,
            id="ca303-consultar-contrato",
        ),
        pytest.param(
            lambda cliente: enviar_correccion(
                cliente, ID_ENORME, datos_contrato(TEMPORAL_ANA)
            ),
            CONTRATO_NO_ENCONTRADO,
            id="ca303-corregir-contrato",
        ),
        pytest.param(
            lambda cliente: cliente.delete(f"/contratos/{ID_ENORME}"),
            CONTRATO_NO_ENCONTRADO,
            id="ca303-anular-contrato",
        ),
    ],
)
def test_ca302_303_id_que_no_cabe_en_bigint_da_404(cliente_con_contratos, peticion, cuerpo):
    respuesta = peticion(cliente_con_contratos)

    assert respuesta.status_code == 404, respuesta.text
    assert respuesta.json() == cuerpo


def test_ca304_email_repetido_con_mayusculas_que_no_son_ascii():
    escribir_empleados(ANA | {"email": "ÑANA@empresa.com"})
    contenido_antes = leer_contenido()

    with TestClient(app) as cliente:
        respuesta = cliente.post(
            "/empleados", json=ALTA_EVA | {"email": "ñana@empresa.com"}
        )

        assert respuesta.status_code == 409, respuesta.text
        assert respuesta.json() == EMAIL_REPETIDO
        comprobar_no_guarda_nada(cliente, 2, contenido_antes)


@pytest.mark.parametrize(
    ("empleados", "contratos", "peticion"),
    [
        pytest.param(
            [ANA | {"id": ID_MAXIMO}], [], DOCE_PETICIONES["alta"], id="empleados"
        ),
        pytest.param(
            [ANA],
            [TEMPORAL_ANA | {"id_contrato": ID_MAXIMO}],
            lambda cliente: enviar_contrato(cliente, 1, datos_contrato(PRACTICAS_ANA)),
            id="contratos",
        ),
    ],
)
def test_ca305_id_siguiente_que_no_cabe_en_bigint_da_500(empleados, contratos, peticion):
    escribir_datos(empleados, contratos)
    contenido_antes = leer_contenido()

    with TestClient(app, raise_server_exceptions=False) as cliente:
        comprobar_500(peticion(cliente))

    assert leer_contenido() == contenido_antes
