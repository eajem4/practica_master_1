import json

import pytest
from fastapi.testclient import TestClient

from app import storage
from app.main import app
from tests.utilidades import (
    ALTA_EVA,
    ANA,
    CUERPO_ILEGIBLE,
    EMAIL_LARGO,
    EMAIL_REPETIDO,
    EVA,
    FICHERO_CORTADO,
    LUIS,
    MARTA,
    NO_CODIFICABLE,
    alta_con_literal,
    comprobar_422,
    comprobar_422_de_un_campo,
    comprobar_422_de_un_parametro,
    comprobar_422_del_cuerpo,
    comprobar_422_reducido,
    comprobar_422_reducido_del_cuerpo,
    comprobar_fichero_danado,
    comprobar_no_encontrado,
    comprobar_no_guarda_nada,
    dar_de_alta,
    datos_alta,
    enviar_alta_con_escapes,
    enviar_cuerpo,
    escribir_empleados,
    escribir_texto,
    guardado_que_falla,
    leer_fichero,
    sin_campo,
)


def arrancar_y_parar():
    with TestClient(app):
        pass


# --- alta ---


def test_ca01_alta_devuelve_201_y_el_empleado(cliente):
    respuesta = cliente.post("/empleados", json=datos_alta(ANA))

    assert respuesta.status_code == 201
    assert respuesta.json() == ANA


@pytest.mark.parametrize("cargo", ["desarrollador", "analista", "manager", "soporte"])
def test_ca02_alta_acepta_cada_cargo(cliente, cargo):
    respuesta = cliente.post("/empleados", json=datos_alta(ANA, cargo=cargo))

    assert respuesta.status_code == 201
    assert respuesta.json()["cargo"] == cargo


@pytest.mark.parametrize(
    "datos",
    [
        pytest.param(datos_alta(ANA, email="ana-empresa"), id="ca03-email-invalido"),
        pytest.param(datos_alta(ANA, cargo="director"), id="ca04-cargo-invalido"),
        pytest.param(sin_campo(datos_alta(ANA), "nombre"), id="ca05-sin-nombre"),
        pytest.param(sin_campo(datos_alta(ANA), "email"), id="ca06-sin-email"),
        pytest.param(sin_campo(datos_alta(ANA), "cargo"), id="ca07-sin-cargo"),
        pytest.param(datos_alta(ANA, nombre=""), id="ca08-nombre-vacio"),
        pytest.param(datos_alta(ANA, nombre="   "), id="ca09-nombre-con-espacios"),
        pytest.param(datos_alta(ANA, nombre=" \t\n"), id="ca35-nombre-con-espaciado"),
    ],
)
def test_ca03_04_05_06_07_08_09_35_alta_no_valida_da_422_y_no_guarda(cliente, datos):
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = cliente.post("/empleados", json=datos)

    comprobar_422(respuesta)
    comprobar_no_guarda_nada(cliente, 1, contenido_antes)


def test_ca10_alta_se_conserva_al_volver_a_arrancar():
    with TestClient(app) as cliente:
        dar_de_alta(cliente, datos_alta(ANA))
    storage.reset()

    with TestClient(app) as cliente:
        respuesta = cliente.get("/empleados/1")

    assert respuesta.status_code == 200
    assert respuesta.json() == ANA


def test_ca11_alta_se_guarda_en_el_fichero_sin_parar_la_api(cliente):
    dar_de_alta(cliente, datos_alta(ANA))

    assert leer_fichero() == {"empleados": [ANA], "contratos": []}


def test_ca12_ids_consecutivos_desde_1(cliente):
    ana = dar_de_alta(cliente, datos_alta(ANA))
    luis = dar_de_alta(cliente, datos_alta(LUIS))

    assert [ana["id"], luis["id"]] == [1, 2]


def test_ca13_id_cuenta_a_los_empleados_de_baja():
    escribir_empleados(ANA, LUIS, MARTA)

    with TestClient(app) as cliente:
        respuesta = cliente.post("/empleados", json=ALTA_EVA)

    assert respuesta.status_code == 201
    assert respuesta.json()["id"] == 4


def test_ca14_alta_ignora_activo(cliente):
    respuesta = cliente.post("/empleados", json=datos_alta(ANA, activo=False))

    assert respuesta.status_code == 201
    assert respuesta.json()["activo"] is True


def test_ca15_email_repetido_da_409_y_no_guarda(cliente):
    dar_de_alta(cliente, datos_alta(ANA))
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = cliente.post("/empleados", json=ALTA_EVA | {"email": "ANA@empresa.com"})

    assert respuesta.status_code == 409
    assert respuesta.json() == EMAIL_REPETIDO
    comprobar_no_guarda_nada(cliente, 2, contenido_antes)


@pytest.mark.parametrize(
    ("guardado", "email"),
    [
        pytest.param(ANA | {"activo": False}, "ANA@empresa.com", id="ca16-de-baja"),
        pytest.param(
            ANA | {"email": "Ana@EMPRESA.com"},
            "ana@empresa.com",
            id="ca36-mayusculas-en-el-fichero",
        ),
    ],
)
def test_ca16_36_email_repetido_con_el_del_fichero_da_409(guardado, email):
    escribir_empleados(guardado)
    contenido_antes = storage.RUTA_DB.read_bytes()

    with TestClient(app) as cliente:
        respuesta = cliente.post("/empleados", json=ALTA_EVA | {"email": email})

        assert respuesta.status_code == 409
        assert respuesta.json() == EMAIL_REPETIDO
        comprobar_no_guarda_nada(cliente, 2, contenido_antes)


def test_ca17_alta_ignora_id(cliente):
    respuesta = cliente.post("/empleados", json=datos_alta(ANA, id=50))

    assert respuesta.status_code == 201
    assert respuesta.json()["id"] == 1


def test_ca18_email_se_pasa_entero_a_minusculas(cliente):
    respuesta = cliente.post("/empleados", json=datos_alta(ANA, email="Ana@EMPRESA.com"))

    assert respuesta.status_code == 201
    assert respuesta.json()["email"] == "ana@empresa.com"


def test_ca19_nombre_se_recorta_sin_tocar_el_interior(cliente):
    respuesta = cliente.post("/empleados", json=datos_alta(ANA, nombre=" \tAna\tLópez\n "))

    assert respuesta.status_code == 201
    assert respuesta.json()["nombre"] == "Ana\tLópez"


def test_ca52_422_sin_texto_no_codificable_conserva_input(cliente):
    respuesta = cliente.post("/empleados", json=datos_alta(ANA, email="ana-empresa"))

    error = comprobar_422_de_un_campo(respuesta, "email")
    assert error["input"] == "ana-empresa"


def test_ca61_email_no_valido_en_minusculas_da_422_y_no_guarda(cliente_con_500):
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = cliente_con_500.post("/empleados", json=datos_alta(ANA, email=EMAIL_LARGO))

    error = comprobar_422_de_un_campo(respuesta, "email")
    assert error["input"] == EMAIL_LARGO
    comprobar_no_guarda_nada(cliente_con_500, 1, contenido_antes)


# --- alta: texto no codificable ---


@pytest.mark.parametrize(
    "cambio",
    [
        pytest.param({"nombre": f"Eva {NO_CODIFICABLE}"}, id="ca42-nombre"),
        pytest.param({"email": f"eva{NO_CODIFICABLE}@empresa.com"}, id="ca43-email"),
        pytest.param({"cargo": f"manager{NO_CODIFICABLE}"}, id="ca44-cargo"),
    ],
)
def test_ca42_43_44_texto_no_codificable_da_422_y_no_guarda(cliente_con_500, cambio):
    dar_de_alta(cliente_con_500, datos_alta(ANA))
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = enviar_alta_con_escapes(cliente_con_500, ALTA_EVA | cambio)

    comprobar_422(respuesta)
    comprobar_no_guarda_nada(cliente_con_500, 2, contenido_antes)


@pytest.mark.parametrize(
    ("campo", "valor"),
    [
        pytest.param("nombre", f"Eva {NO_CODIFICABLE}", id="nombre"),
        pytest.param("email", f"eva{NO_CODIFICABLE}@empresa.com", id="email"),
        pytest.param("cargo", f"manager{NO_CODIFICABLE}", id="cargo"),
    ],
)
def test_ca45_422_reducido_indica_el_campo(cliente_con_500, campo, valor):
    respuesta = enviar_alta_con_escapes(cliente_con_500, ALTA_EVA | {campo: valor})

    comprobar_422_reducido(respuesta, campo)


def test_ca46_422_reducido_si_el_texto_esta_en_un_campo_ignorado(cliente_con_500):
    contenido_antes = storage.RUTA_DB.read_bytes()
    datos = sin_campo(ALTA_EVA, "cargo") | {"apodo": NO_CODIFICABLE}

    respuesta = enviar_alta_con_escapes(cliente_con_500, datos)

    comprobar_422_reducido(respuesta, "cargo")
    comprobar_no_guarda_nada(cliente_con_500, 1, contenido_antes)


def test_ca47_texto_no_codificable_en_campo_ignorado_no_impide_el_alta(cliente_con_500):
    respuesta = enviar_alta_con_escapes(
        cliente_con_500, datos_alta(ANA, apodo=NO_CODIFICABLE)
    )

    assert respuesta.status_code == 201
    assert respuesta.json() == ANA


def test_ca51_texto_no_codificable_en_el_nombre_del_email_da_422(cliente_con_500):
    contenido_antes = storage.RUTA_DB.read_bytes()
    email = f'"Eva {NO_CODIFICABLE}" <eva@empresa.com>'

    respuesta = enviar_alta_con_escapes(cliente_con_500, ALTA_EVA | {"email": email})

    comprobar_422_de_un_campo(respuesta, "email")
    comprobar_no_guarda_nada(cliente_con_500, 1, contenido_antes)


# --- alta: números no finitos ---


@pytest.mark.parametrize(
    ("campo", "literal"),
    [
        pytest.param("nombre", "NaN", id="ca53-nombre-nan"),
        pytest.param("nombre", "Infinity", id="ca53-nombre-infinity"),
        pytest.param("nombre", "-Infinity", id="ca53-nombre-menos-infinity"),
        pytest.param("nombre", "1e999", id="ca53-nombre-que-desborda"),
        pytest.param("nombre", "[NaN]", id="ca53-nombre-lista-con-nan"),
        pytest.param("email", "NaN", id="ca54-email-nan"),
        pytest.param("cargo", "NaN", id="ca54-cargo-nan"),
    ],
)
def test_ca53_54_numero_no_finito_da_422_reducido_y_no_guarda(
    cliente_con_500, campo, literal
):
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = enviar_cuerpo(cliente_con_500, alta_con_literal(ALTA_EVA, campo, literal))

    comprobar_422_reducido(respuesta, campo)
    comprobar_no_guarda_nada(cliente_con_500, 1, contenido_antes)


@pytest.mark.parametrize("cuerpo", ["NaN", "[NaN]"])
def test_ca55_numero_no_finito_como_cuerpo_da_422_reducido_y_no_guarda(
    cliente_con_500, cuerpo
):
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = enviar_cuerpo(cliente_con_500, cuerpo)

    comprobar_422_reducido_del_cuerpo(respuesta)
    comprobar_no_guarda_nada(cliente_con_500, 1, contenido_antes)


def test_ca56_422_reducido_si_el_numero_no_finito_esta_en_un_campo_ignorado(
    cliente_con_500,
):
    contenido_antes = storage.RUTA_DB.read_bytes()
    cuerpo = alta_con_literal(sin_campo(ALTA_EVA, "nombre"), "puntos", "NaN")

    respuesta = enviar_cuerpo(cliente_con_500, cuerpo)

    comprobar_422_reducido(respuesta, "nombre")
    comprobar_no_guarda_nada(cliente_con_500, 1, contenido_antes)


def test_ca57_numero_no_finito_en_campo_ignorado_no_impide_el_alta(cliente_con_500):
    cuerpo = alta_con_literal(datos_alta(ANA), "puntos", "NaN")

    respuesta = enviar_cuerpo(cliente_con_500, cuerpo)

    assert respuesta.status_code == 201
    assert respuesta.json() == ANA


# --- alta: cuerpos que no son UTF-8 o sin Content-Type JSON ---


@pytest.mark.parametrize(
    ("cuerpo", "tipo"),
    [
        pytest.param(b"\xff\xfe", None, id="bytes-sin-content-type"),
        pytest.param(b'{"nombre":"\xff"}', None, id="objeto-sin-content-type"),
        pytest.param(b"\xff", "text/plain", id="byte-con-text-plain"),
    ],
)
def test_ca58_cuerpo_que_no_es_utf8_sin_content_type_json_da_422_reducido(
    cliente_con_500, cuerpo, tipo
):
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = enviar_cuerpo(cliente_con_500, cuerpo, tipo)

    comprobar_422_reducido_del_cuerpo(respuesta)
    comprobar_no_guarda_nada(cliente_con_500, 1, contenido_antes)


def test_ca59_cuerpo_que_no_es_utf8_con_content_type_json_da_400(cliente_con_500):
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = enviar_cuerpo(cliente_con_500, b'{"nombre":"\xff"}')

    assert respuesta.status_code == 400
    assert respuesta.json() == CUERPO_ILEGIBLE
    comprobar_no_guarda_nada(cliente_con_500, 1, contenido_antes)


def test_ca60_alta_sin_content_type_da_422_con_input_y_no_guarda(cliente_con_500):
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = enviar_cuerpo(cliente_con_500, json.dumps(datos_alta(ANA)), tipo=None)

    assert "input" in comprobar_422_del_cuerpo(respuesta)
    comprobar_no_guarda_nada(cliente_con_500, 1, contenido_antes)


# --- guardado que falla ---


def test_ca48_guardado_fallido_conserva_el_fichero():
    escribir_empleados(ANA, LUIS, MARTA)
    contenido_antes = storage.RUTA_DB.read_bytes()

    with TestClient(app, raise_server_exceptions=False) as cliente:
        with guardado_que_falla():
            cliente.post("/empleados", json=ALTA_EVA)

    assert storage.RUTA_DB.read_bytes() == contenido_antes


def test_ca49_alta_con_guardado_fallido_da_500_y_deja_libre_el_id():
    escribir_empleados(ANA, LUIS, MARTA)

    with TestClient(app, raise_server_exceptions=False) as cliente:
        with guardado_que_falla():
            respuesta = cliente.post("/empleados", json=ALTA_EVA)

        assert respuesta.status_code == 500
        comprobar_no_encontrado(cliente, 4)
        assert dar_de_alta(cliente, ALTA_EVA)["id"] == 4


def test_ca50_guardado_fallido_no_crea_el_fichero(cliente_con_500):
    storage.RUTA_DB.unlink()

    with guardado_que_falla():
        cliente_con_500.post("/empleados", json=datos_alta(ANA))

    assert not storage.RUTA_DB.exists()


# --- consulta ---


def test_ca20_consulta_devuelve_el_empleado_pedido(cliente):
    dar_de_alta(cliente, datos_alta(ANA))
    dar_de_alta(cliente, datos_alta(LUIS))

    respuesta = cliente.get("/empleados/2")

    assert respuesta.status_code == 200
    assert respuesta.json() == LUIS


def test_ca21_consulta_devuelve_empleado_de_baja():
    escribir_empleados(ANA, LUIS, MARTA)

    with TestClient(app) as cliente:
        respuesta = cliente.get("/empleados/3")

    assert respuesta.status_code == 200
    assert respuesta.json() == MARTA


@pytest.mark.parametrize(
    "id_empleado",
    [
        pytest.param(1, id="ca22-id-1"),
        pytest.param(0, id="ca39-id-0"),
        pytest.param(-1, id="ca39-id-negativo"),
    ],
)
def test_ca22_39_id_inexistente_da_404(cliente, id_empleado):
    comprobar_no_encontrado(cliente, id_empleado)


def test_ca23_id_no_entero_da_422(cliente):
    comprobar_422(cliente.get("/empleados/abc"))


# --- listado ---


def test_ca62_listado_devuelve_a_todos_los_dados_de_alta(cliente):
    for alta in (datos_alta(ANA), datos_alta(LUIS), ALTA_EVA):
        dar_de_alta(cliente, alta)

    respuesta = cliente.get("/empleados")

    assert respuesta.status_code == 200
    assert respuesta.json() == [ANA, LUIS, EVA]


def test_ca63_listado_vacio_si_no_hay_empleados(cliente):
    respuesta = cliente.get("/empleados")

    assert respuesta.status_code == 200
    assert respuesta.json() == []


@pytest.mark.parametrize(
    "guardados",
    [
        pytest.param([ANA, LUIS, MARTA], id="ca64-incluye-los-de-baja"),
        pytest.param([MARTA, ANA, LUIS], id="ca65-ordena-por-id"),
    ],
)
def test_ca64_65_listado_de_los_guardados_ordenado_por_id(guardados):
    escribir_empleados(*guardados)

    with TestClient(app) as cliente:
        respuesta = cliente.get("/empleados")

    assert respuesta.status_code == 200
    assert respuesta.json() == [ANA, LUIS, MARTA]


# --- listado: filtros ---


def test_ca66_filtro_por_cargo(cliente):
    for alta in (datos_alta(ANA), datos_alta(LUIS), datos_alta(EVA, cargo="desarrollador")):
        dar_de_alta(cliente, alta)

    respuesta = cliente.get("/empleados", params={"cargo": "desarrollador"})

    assert respuesta.status_code == 200
    assert respuesta.json() == [ANA, EVA | {"cargo": "desarrollador"}]


@pytest.mark.parametrize(
    ("activo", "esperados"),
    [
        pytest.param("true", [ANA, LUIS], id="ca67-activos"),
        pytest.param("false", [MARTA], id="ca68-de-baja"),
    ],
)
def test_ca67_68_filtro_por_activo(activo, esperados):
    escribir_empleados(ANA, LUIS, MARTA)

    with TestClient(app) as cliente:
        respuesta = cliente.get("/empleados", params={"activo": activo})

    assert respuesta.status_code == 200
    assert respuesta.json() == esperados


def test_ca69_filtro_sin_coincidencias_devuelve_lista_vacia(cliente):
    dar_de_alta(cliente, datos_alta(ANA))
    dar_de_alta(cliente, datos_alta(LUIS))

    respuesta = cliente.get("/empleados", params={"cargo": "manager"})

    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_ca71_filtros_combinados():
    escribir_empleados(ANA, LUIS, MARTA | {"cargo": "desarrollador"})

    with TestClient(app) as cliente:
        respuesta = cliente.get(
            "/empleados", params={"cargo": "desarrollador", "activo": "true"}
        )

    assert respuesta.status_code == 200
    assert respuesta.json() == [ANA]


def test_ca73_listado_filtrado_ordenado_por_id():
    marta = MARTA | {"cargo": "desarrollador"}
    escribir_empleados(marta, LUIS, ANA)

    with TestClient(app) as cliente:
        respuesta = cliente.get("/empleados", params={"cargo": "desarrollador"})

    assert respuesta.status_code == 200
    assert respuesta.json() == [ANA, marta]


@pytest.mark.parametrize(
    ("consulta", "parametro"),
    [
        pytest.param({"cargo": "director"}, "cargo", id="ca70-cargo-no-permitido"),
        pytest.param({"activo": "quizás"}, "activo", id="ca72-activo-no-valido"),
        pytest.param({"cargo": ""}, "cargo", id="ca74-cargo-vacio"),
        pytest.param({"activo": ""}, "activo", id="ca74-activo-vacio"),
        pytest.param({"puesto": "analista"}, "puesto", id="ca75-desconocido"),
        pytest.param(
            {"cargo": "analista", "puesto": "x"},
            "puesto",
            id="ca75-desconocido-con-filtro-valido",
        ),
    ],
)
def test_ca70_72_74_75_consulta_no_valida_da_422(cliente, consulta, parametro):
    dar_de_alta(cliente, datos_alta(ANA))

    respuesta = cliente.get("/empleados", params=consulta)

    comprobar_422_de_un_parametro(respuesta, parametro)


# --- arranque ---


def test_ca24_arranque_recupera_todos_los_empleados():
    escribir_empleados(ANA, LUIS, MARTA)

    with TestClient(app) as cliente:
        respuestas = [cliente.get(f"/empleados/{id_empleado}") for id_empleado in (1, 2, 3)]

    assert [respuesta.status_code for respuesta in respuestas] == [200, 200, 200]
    assert [respuesta.json() for respuesta in respuestas] == [ANA, LUIS, MARTA]


def test_ca25_cargar_otra_vez_no_duplica_empleados():
    escribir_empleados(ANA, LUIS, MARTA)

    with TestClient(app) as cliente:
        storage.cargar()
        dar_de_alta(cliente, ALTA_EVA)

    ids = [empleado["id"] for empleado in leer_fichero()["empleados"]]
    assert sorted(ids) == [1, 2, 3, 4]


def test_ca26_id_sigue_al_mayor_del_fichero():
    escribir_empleados(ANA, LUIS, MARTA | {"id": 5})

    with TestClient(app) as cliente:
        respuesta = cliente.post("/empleados", json=ALTA_EVA)

    assert respuesta.status_code == 201
    assert respuesta.json()["id"] == 6


def test_ca27_alta_conserva_los_empleados_del_fichero():
    escribir_empleados(ANA, LUIS, MARTA)

    with TestClient(app) as cliente:
        eva = dar_de_alta(cliente, ALTA_EVA)

    empleados = leer_fichero()["empleados"]
    assert len(empleados) == 4
    for empleado in (ANA, LUIS, MARTA, eva):
        assert empleado in empleados


def test_ca28_arranca_vacia_si_no_existe_el_fichero():
    storage.RUTA_DB.unlink()

    with TestClient(app) as cliente:
        comprobar_no_encontrado(cliente, 1)


def test_ca29_primera_alta_crea_el_fichero():
    storage.RUTA_DB.unlink()

    with TestClient(app) as cliente:
        ana = dar_de_alta(cliente, datos_alta(ANA))

    assert ana["id"] == 1
    assert leer_fichero()["empleados"] == [ANA]


@pytest.mark.parametrize(
    "cambio",
    [
        pytest.param({"email": "Ana@EMPRESA.com"}, id="ca37-email-con-mayusculas"),
        pytest.param({"nombre": " Ana López "}, id="ca38-nombre-con-espacios"),
    ],
)
def test_ca37_38_arranque_no_normaliza_los_datos(cambio):
    escribir_empleados(ANA | cambio)

    with TestClient(app) as cliente:
        respuesta = cliente.get("/empleados/1")

    assert respuesta.status_code == 200
    assert respuesta.json() == ANA | cambio


# --- fichero dañado ---


def test_ca30_fichero_cortado_impide_arrancar():
    escribir_texto(FICHERO_CORTADO)

    comprobar_fichero_danado(arrancar_y_parar)


def test_ca32_arranque_fallido_no_modifica_el_fichero():
    escribir_texto(FICHERO_CORTADO)
    contenido_antes = storage.RUTA_DB.read_bytes()

    comprobar_fichero_danado(arrancar_y_parar)

    assert storage.RUTA_DB.read_bytes() == contenido_antes


def test_ca31_cargar_fichero_cortado_lanza_value_error():
    escribir_texto(FICHERO_CORTADO)

    comprobar_fichero_danado(storage.cargar)


@pytest.mark.parametrize(
    "empleados",
    [
        pytest.param([sin_campo(ANA, "email")], id="ca33-falta-el-email"),
        pytest.param([ANA, LUIS | {"id": 1}], id="ca34-id-repetido"),
        pytest.param([ANA | {"nombre": "   "}], id="ca41-nombre-con-espacios"),
    ],
)
def test_ca33_34_41_cargar_datos_que_incumplen_el_formato(empleados):
    escribir_empleados(*empleados)

    comprobar_fichero_danado(storage.cargar)


def test_ca40_cargar_fichero_de_0_bytes_lanza_value_error():
    escribir_texto("")

    comprobar_fichero_danado(storage.cargar)

    assert storage.RUTA_DB.read_bytes() == b""
