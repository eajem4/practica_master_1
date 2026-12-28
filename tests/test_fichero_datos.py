"""Fichero de datos SQLite: arranque y fallos con la API en marcha (sprint 6)."""

import pytest
from fastapi.testclient import TestClient

from app import storage
from app.main import app
from tests.utilidades import (
    ALTA_EVA,
    ANA,
    CONTRATO_ANULADO,
    CONTRATO_NO_ENCONTRADO,
    CUATRO_CONTRATOS,
    DOCE_PETICIONES,
    EMAIL_REPETIDO,
    EMPLEADO_DE_BAJA,
    LUIS,
    MARTA,
    NO_ENCONTRADO,
    PRACTICAS_ANA,
    TEMPORAL_ANA,
    TEMPORAL_MARTA,
    TRES_EMPLEADOS,
    anular_contrato,
    api_con_contratos,
    cambiar_fichero,
    comprobar_422_de_un_parametro,
    comprobar_500,
    comprobar_empleado,
    comprobar_fichero_danado,
    comprobar_listado,
    comprobar_no_arranca,
    comprobar_no_guarda_nada,
    cortar_fichero,
    dar_de_alta,
    datos_actualizacion,
    datos_alta,
    datos_contrato,
    enviar_actualizacion,
    enviar_contrato,
    enviar_correccion,
    escribir_datos,
    escribir_empleados,
    fichero_bloqueado,
    guardado_que_falla,
    interrumpir_api,
    leer_fichero,
    otros_ficheros,
    registrar_contrato,
    sin_permiso_de_escritura,
    sin_permiso_de_lectura,
    sin_permiso_en_la_carpeta,
)

EVA_CON_ID_4 = ALTA_EVA | {"id": 4, "activo": True}
FICHERO_VACIO = {"empleados": [], "contratos": []}

NO_SE_PUEDE_CREAR = "No se puede crear el fichero de datos"
NO_SE_PUEDE_LEER = "No se puede leer el fichero de datos"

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


# --- arranque: creación del fichero ---


def test_ca281_arranque_crea_la_carpeta_y_el_fichero_vacio(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "RUTA_DB", tmp_path / "nueva" / "empleados.db")

    with TestClient(app):
        assert leer_fichero() == FICHERO_VACIO


def test_ca284_guardado_fallido_al_crear_impide_arrancar():
    storage.RUTA_DB.unlink()

    with guardado_que_falla():
        comprobar_no_arranca(OSError, NO_SE_PUEDE_CREAR)

    assert not storage.RUTA_DB.exists()
    assert otros_ficheros() == []


def test_ca284_carpeta_ocupada_por_un_fichero_impide_arrancar(tmp_path, monkeypatch):
    storage.RUTA_DB.unlink()
    ocupada = tmp_path / "ocupada"
    ocupada.write_text("otro fichero", encoding="utf-8")
    monkeypatch.setattr(storage, "RUTA_DB", ocupada / "empleados.db")

    comprobar_no_arranca(OSError, NO_SE_PUEDE_CREAR)

    assert list(tmp_path.iterdir()) == [ocupada]
    assert ocupada.read_text(encoding="utf-8") == "otro fichero"


def test_ca285_sin_permiso_en_la_carpeta_impide_arrancar():
    storage.RUTA_DB.unlink()

    with sin_permiso_en_la_carpeta():
        comprobar_no_arranca(OSError, NO_SE_PUEDE_CREAR)

    assert not storage.RUTA_DB.exists()


@pytest.mark.parametrize("byte", [50, 10000])
def test_ca288_creacion_interrumpida_no_impide_volver_a_arrancar(byte):
    storage.RUTA_DB.unlink()
    interrumpir_api("arrancar", byte)

    with TestClient(app):
        assert leer_fichero() == FICHERO_VACIO


# --- arranque: fichero que ya existe ---


@pytest.mark.parametrize(
    ("empleados", "tabla"),
    [
        pytest.param([ANA], "contratos", id="sin-contratos"),
        pytest.param([], "empleados", id="sin-empleados"),
    ],
)
def test_ca282_arranque_sin_una_de_las_tablas(empleados, tabla):
    escribir_empleados(*empleados)
    cambiar_fichero(f"DROP TABLE {tabla}")

    comprobar_fichero_danado()


def test_ca283_arranque_admite_un_email_repetido():
    luis = LUIS | {"email": "ana@empresa.com"}
    escribir_empleados(ANA, luis)

    with TestClient(app) as cliente:
        comprobar_listado(cliente.get("/empleados"), [ANA, luis])


def test_ca315_arranque_con_un_texto_que_no_es_utf8():
    escribir_empleados(ANA, sin_restricciones=True)
    cambiar_fichero("UPDATE empleados SET nombre = CAST(X'416E61FF' AS TEXT)")

    comprobar_fichero_danado()


def test_ca286_fichero_bloqueado_impide_arrancar():
    escribir_empleados(ANA)
    contenido_antes = storage.RUTA_DB.read_bytes()

    with fichero_bloqueado():
        comprobar_no_arranca(OSError, NO_SE_PUEDE_LEER)

    assert storage.RUTA_DB.read_bytes() == contenido_antes


def test_ca314_bloqueo_que_termina_durante_el_arranque():
    escribir_empleados(ANA)

    with fichero_bloqueado(segundos=1):
        with TestClient(app) as cliente:
            comprobar_empleado(cliente.get("/empleados/1"), ANA)


def test_ca287_sin_permiso_de_lectura_impide_arrancar():
    escribir_empleados(ANA)
    contenido_antes = storage.RUTA_DB.read_bytes()

    with sin_permiso_de_lectura():
        comprobar_no_arranca(OSError, NO_SE_PUEDE_LEER)

    assert storage.RUTA_DB.read_bytes() == contenido_antes


@pytest.mark.parametrize("byte", [50, 10000])
def test_ca289_correccion_interrumpida_no_deja_nada_a_medias(byte):
    escribir_datos(TRES_EMPLEADOS, CUATRO_CONTRATOS)
    interrumpir_api("corregir", byte)

    with TestClient(app):
        contenido = leer_fichero()

    assert contenido["empleados"] == TRES_EMPLEADOS
    assert contenido["contratos"][1:] == CUATRO_CONTRATOS[1:]
    assert contenido["contratos"][0] in (
        TEMPORAL_ANA,
        TEMPORAL_ANA | {"salario_anual": 26000},
    )


# --- guardado ---


def test_ca290_todos_los_datos_quedan_en_un_solo_fichero():
    storage.RUTA_DB.unlink()

    with TestClient(app) as cliente:
        dar_de_alta(cliente, datos_alta(ANA))
        registrar_contrato(cliente, TEMPORAL_ANA)

        assert leer_fichero() == {"empleados": [ANA], "contratos": [TEMPORAL_ANA]}
        assert otros_ficheros() == []


def test_ca291_guardado_fallido_no_deja_nada_al_volver_a_arrancar():
    with api_con_contratos(*CUATRO_CONTRATOS) as cliente:
        with guardado_que_falla():
            comprobar_500(cliente.post("/empleados", json=ALTA_EVA))

    with TestClient(app) as cliente:
        comprobar_listado(cliente.get("/empleados"), TRES_EMPLEADOS)
        assert otros_ficheros() == []


# --- el fichero no se puede leer con la API en marcha ---


@pytest.mark.parametrize("peticion", casos(*DOCE_PETICIONES))
def test_ca292_fichero_borrado_da_500_y_no_se_crea_otro(cliente_con_contratos, peticion):
    storage.RUTA_DB.unlink()

    comprobar_500(peticion(cliente_con_contratos))

    assert not storage.RUTA_DB.exists()


@pytest.mark.parametrize("peticion", casos(*DOCE_PETICIONES))
def test_ca293_fichero_cortado_da_500_y_no_se_toca(cliente_con_contratos, peticion):
    cortar_fichero()
    contenido_antes = storage.RUTA_DB.read_bytes()

    comprobar_500(peticion(cliente_con_contratos))

    assert storage.RUTA_DB.read_bytes() == contenido_antes


@pytest.mark.parametrize("peticion", TRES_PETICIONES)
def test_ca295_fichero_bloqueado_da_500_y_no_se_toca(cliente_con_contratos, peticion):
    contenido_antes = storage.RUTA_DB.read_bytes()

    with fichero_bloqueado():
        comprobar_500(peticion(cliente_con_contratos))

    assert storage.RUTA_DB.read_bytes() == contenido_antes


@pytest.mark.parametrize("peticion", TRES_PETICIONES)
def test_ca296_sin_permiso_de_lectura_da_500_y_no_se_toca(cliente_con_contratos, peticion):
    contenido_antes = storage.RUTA_DB.read_bytes()

    with sin_permiso_de_lectura():
        comprobar_500(peticion(cliente_con_contratos))

    assert storage.RUTA_DB.read_bytes() == contenido_antes


@pytest.mark.parametrize(
    "impedir_la_lectura",
    [
        pytest.param(fichero_bloqueado, id="ca297-bloqueo"),
        pytest.param(sin_permiso_de_lectura, id="ca298-permiso"),
    ],
)
def test_ca297_298_se_sigue_trabajando_al_recuperar_el_fichero(
    cliente_con_contratos, impedir_la_lectura
):
    with impedir_la_lectura():
        comprobar_500(cliente_con_contratos.get("/empleados"))

    comprobar_listado(cliente_con_contratos.get("/empleados"), TRES_EMPLEADOS)
    assert dar_de_alta(cliente_con_contratos, ALTA_EVA)["id"] == 4


@pytest.mark.parametrize(
    ("modo", "peticion", "codigo", "cuerpo"),
    [
        pytest.param(
            "EXCLUSIVE",
            DOCE_PETICIONES["listar-empleados"],
            200,
            TRES_EMPLEADOS,
            id="consulta",
        ),
        pytest.param(
            "EXCLUSIVE", DOCE_PETICIONES["alta"], 201, EVA_CON_ID_4, id="alta"
        ),
        pytest.param(
            "IMMEDIATE",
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
    with fichero_bloqueado(modo, segundos=1):
        respuesta = peticion(cliente_con_contratos)

    assert respuesta.status_code == codigo, respuesta.text
    assert respuesta.json() == cuerpo


def test_ca301_consulta_no_valida_prevalece_sobre_el_fichero_borrado(cliente_con_contratos):
    storage.RUTA_DB.unlink()

    respuesta = cliente_con_contratos.get("/empleados", params={"cargo": "director"})

    comprobar_422_de_un_parametro(respuesta, "cargo")
    assert not storage.RUTA_DB.exists()


# --- el fichero se puede leer, pero no escribir ---


@pytest.mark.parametrize(
    "impedir_la_escritura",
    [
        pytest.param(lambda: fichero_bloqueado("IMMEDIATE"), id="ca299-bloqueo"),
        pytest.param(sin_permiso_de_escritura, id="ca300-permiso"),
    ],
)
def test_ca299_300_sin_poder_escribir_arranca_y_solo_fallan_los_cambios(
    impedir_la_escritura,
):
    escribir_datos(TRES_EMPLEADOS, CUATRO_CONTRATOS)
    contenido_antes = storage.RUTA_DB.read_bytes()

    with impedir_la_escritura():
        with TestClient(app, raise_server_exceptions=False) as cliente:
            comprobar_listado(cliente.get("/empleados"), TRES_EMPLEADOS)
            comprobar_500(cliente.post("/empleados", json=ALTA_EVA))

    assert storage.RUTA_DB.read_bytes() == contenido_antes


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
    with fichero_bloqueado("IMMEDIATE"):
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

    with fichero_bloqueado("IMMEDIATE"):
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
    cambiar_fichero(dano)
    contenido_antes = storage.RUTA_DB.read_bytes()

    comprobar_500(peticion(cliente_sin_restricciones))

    assert storage.RUTA_DB.read_bytes() == contenido_antes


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
    cambiar_fichero(dano)

    comprobar_listado(cliente_sin_restricciones.get("/empleados"), TRES_EMPLEADOS)


def test_ca307_dano_en_un_contrato_no_impide_un_alta(cliente_sin_restricciones):
    cambiar_fichero(SALARIO_CERO)

    assert dar_de_alta(cliente_sin_restricciones, ALTA_EVA)["id"] == 4

    contenido = leer_fichero()
    assert contenido["empleados"] == [ANA, LUIS, MARTA, EVA_CON_ID_4]
    assert contenido["contratos"][0] == TEMPORAL_ANA | {"salario_anual": 0}


def test_ca308_dano_en_un_contrato_se_detecta_al_volver_a_arrancar():
    with api_con_contratos(*CUATRO_CONTRATOS, sin_restricciones=True) as cliente:
        cambiar_fichero(SALARIO_CERO)
        dar_de_alta(cliente, ALTA_EVA)

    comprobar_fichero_danado()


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
    cambiar_fichero(LUIS_SIN_EMAIL)
    contenido_antes = storage.RUTA_DB.read_bytes()

    comprobar_500(peticion(cliente_sin_restricciones))

    assert storage.RUTA_DB.read_bytes() == contenido_antes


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
    cambiar_fichero(LUIS_DIRECTOR)

    respuesta = peticion(cliente_sin_restricciones)

    assert respuesta.status_code == codigo, respuesta.text
    assert respuesta.json() == cuerpo


# --- las respuestas no cambian con SQLite ---

# No cabe en un entero de SQLite, de 64 bits.
ID_ENORME = 99999999999999999999
# El mayor entero que admite SQLite.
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
def test_ca302_303_id_que_no_cabe_en_sqlite_da_404(cliente_con_contratos, peticion, cuerpo):
    respuesta = peticion(cliente_con_contratos)

    assert respuesta.status_code == 404, respuesta.text
    assert respuesta.json() == cuerpo


def test_ca304_email_repetido_con_mayusculas_que_no_son_ascii():
    escribir_empleados(ANA | {"email": "ÑANA@empresa.com"})
    contenido_antes = storage.RUTA_DB.read_bytes()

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
def test_ca305_id_siguiente_que_no_cabe_en_sqlite_da_500(empleados, contratos, peticion):
    escribir_datos(empleados, contratos)
    contenido_antes = storage.RUTA_DB.read_bytes()

    with TestClient(app, raise_server_exceptions=False) as cliente:
        comprobar_500(peticion(cliente))

    assert storage.RUTA_DB.read_bytes() == contenido_antes
