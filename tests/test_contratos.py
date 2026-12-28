from datetime import date

import pytest
from fastapi.testclient import TestClient

from app import storage
from app.main import app
from tests.utilidades import (
    ALTA_EVA,
    ANA,
    CONTRATO_ANULADO,
    CUERPO_ILEGIBLE,
    EMPLEADO_DE_BAJA,
    INDEFINIDO_LUIS,
    LUIS,
    MARTA,
    NO_CODIFICABLE,
    NO_ENCONTRADO,
    PRACTICAS_ANA,
    SOLAPE_ANA,
    TEMPORAL_ANA,
    TEMPORAL_LUIS,
    TEMPORAL_MARTA,
    alta_con_literal,
    anulado,
    anular_contrato,
    api_con_contratos,
    comprobar_422,
    comprobar_422_de_la_ruta,
    comprobar_422_de_un_campo,
    comprobar_422_de_un_parametro,
    comprobar_422_de_varios,
    comprobar_422_reducido,
    comprobar_contrato,
    comprobar_contrato_como_estaba,
    comprobar_contrato_no_encontrado,
    comprobar_empleado,
    comprobar_fichero_danado,
    comprobar_listado,
    comprobar_registrado,
    corregir_contrato,
    dar_de_alta,
    datos_actualizacion,
    datos_contrato,
    enviar_actualizacion,
    enviar_contrato,
    enviar_correccion,
    escribir_datos,
    escribir_empleados,
    escribir_texto,
    fijar_hoy,
    guardado_que_falla,
    leer_fichero,
    registrar_contrato,
    sin_campo,
)

# El indefinido de Luis, pero de Ana, como en CA-143 y CA-154 a CA-156.
INDEFINIDO_ANA = INDEFINIDO_LUIS | {"id_empleado": 1}


CUATRO_CONTRATOS = [TEMPORAL_ANA, INDEFINIDO_LUIS, PRACTICAS_ANA, TEMPORAL_MARTA]


@pytest.fixture
def cliente_con_contratos():
    """API arrancada con los cuatro contratos de ejemplo; un fallo se recibe como un 500."""
    with api_con_contratos(*CUATRO_CONTRATOS) as cliente:
        yield cliente


def arrancar_y_parar():
    with TestClient(app):
        pass


# --- registro ---


def test_ca105_registro_devuelve_201_y_el_contrato(cliente_con_guardados):
    respuesta = enviar_contrato(cliente_con_guardados, 1, datos_contrato(TEMPORAL_ANA))

    comprobar_registrado(respuesta, TEMPORAL_ANA)


@pytest.mark.parametrize("tipo", ["indefinido", "temporal", "prácticas"])
def test_ca106_registro_acepta_cada_tipo(cliente_con_guardados, tipo):
    respuesta = enviar_contrato(
        cliente_con_guardados, 1, datos_contrato(TEMPORAL_ANA, tipo=tipo)
    )

    assert respuesta.status_code == 201, respuesta.text
    assert respuesta.json()["tipo"] == tipo


def test_ca107_registro_se_guarda_en_el_fichero_sin_parar_la_api(cliente_con_guardados):
    registrar_contrato(cliente_con_guardados, TEMPORAL_ANA)

    assert leer_fichero() == {
        "empleados": [ANA, LUIS, MARTA],
        "contratos": [TEMPORAL_ANA],
    }


def test_ca108_contratos_se_conservan_al_volver_a_arrancar():
    escribir_empleados(ANA, LUIS, MARTA)
    with TestClient(app) as cliente:
        registrar_contrato(cliente, TEMPORAL_ANA)
    storage.reset()

    with TestClient(app) as cliente:
        nuevo = registrar_contrato(cliente, INDEFINIDO_LUIS)

    assert nuevo["id_contrato"] == 2
    assert leer_fichero()["contratos"] == [TEMPORAL_ANA, INDEFINIDO_LUIS]


def test_ca109_ids_consecutivos_entre_todos_los_empleados(cliente_con_guardados):
    contratos = [TEMPORAL_ANA, INDEFINIDO_LUIS, PRACTICAS_ANA]

    registrados = [
        registrar_contrato(cliente_con_guardados, contrato) for contrato in contratos
    ]

    assert registrados == contratos


def test_ca110_id_contrato_sigue_al_mayor_del_fichero():
    with api_con_contratos(TEMPORAL_ANA | {"id_contrato": 5}, INDEFINIDO_LUIS) as cliente:
        nuevo = registrar_contrato(cliente, INDEFINIDO_LUIS)

    assert nuevo["id_contrato"] == 6


@pytest.mark.parametrize(
    ("campo", "valor", "guardado"),
    [
        pytest.param("id_contrato", 50, 1, id="ca127-ignora-id-contrato"),
        pytest.param("salario_anual", 24000.555, 24000.555, id="ca126-tres-decimales"),
        pytest.param("salario_anual", 5000000, 5000000, id="ca164-sin-maximo"),
    ],
)
def test_ca126_127_164_registro_acepta_el_valor(
    cliente_con_guardados, campo, valor, guardado
):
    respuesta = enviar_contrato(
        cliente_con_guardados, 1, datos_contrato(TEMPORAL_ANA, **{campo: valor})
    )

    assert respuesta.status_code == 201, respuesta.text
    assert respuesta.json()[campo] == guardado


@pytest.mark.parametrize(
    "extra",
    [
        pytest.param({"id_empleado": 2}, id="ca128-id-empleado"),
        pytest.param({"departamento": "Ventas"}, id="ca129-campo-desconocido"),
    ],
)
def test_ca128_129_registro_ignora_los_campos_que_sobran(cliente_con_guardados, extra):
    respuesta = enviar_contrato(
        cliente_con_guardados, 1, datos_contrato(TEMPORAL_ANA, **extra)
    )

    comprobar_registrado(respuesta, TEMPORAL_ANA)
    assert leer_fichero()["contratos"] == [TEMPORAL_ANA]


def test_ca131_registro_con_guardado_fallido_da_500_y_deja_libre_el_id(
    cliente_con_guardados,
):
    contenido_antes = storage.RUTA_DB.read_bytes()

    with guardado_que_falla():
        respuesta = enviar_contrato(cliente_con_guardados, 1, datos_contrato(TEMPORAL_ANA))

    assert respuesta.status_code == 500, respuesta.text
    assert storage.RUTA_DB.read_bytes() == contenido_antes
    assert registrar_contrato(cliente_con_guardados, TEMPORAL_ANA)["id_contrato"] == 1
    assert leer_fichero()["contratos"] == [TEMPORAL_ANA]


# --- registro: empleado que no lo admite ---


def test_ca111_registro_para_un_id_inexistente_da_404_y_no_guarda(cliente_con_guardados):
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = enviar_contrato(cliente_con_guardados, 4, datos_contrato(TEMPORAL_ANA))

    assert respuesta.status_code == 404
    assert respuesta.json() == NO_ENCONTRADO
    assert storage.RUTA_DB.read_bytes() == contenido_antes


def test_ca112_registro_para_un_empleado_de_baja_da_409_y_no_guarda(
    cliente_con_guardados,
):
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = enviar_contrato(cliente_con_guardados, 3, datos_contrato(TEMPORAL_MARTA))

    assert respuesta.status_code == 409, respuesta.text
    assert respuesta.json() == EMPLEADO_DE_BAJA
    assert storage.RUTA_DB.read_bytes() == contenido_antes


@pytest.mark.parametrize(
    "id_empleado", [pytest.param(4, id="inexistente"), pytest.param(3, id="de-baja")]
)
def test_ca113_datos_no_validos_prevalecen_sobre_el_empleado(
    cliente_con_guardados, id_empleado
):
    datos = datos_contrato(TEMPORAL_ANA, tipo="becario")

    respuesta = enviar_contrato(cliente_con_guardados, id_empleado, datos)

    comprobar_422_de_un_campo(respuesta, "tipo")


def test_ca132_registro_con_id_no_entero_da_422(cliente_con_guardados):
    comprobar_422(
        enviar_contrato(cliente_con_guardados, "abc", datos_contrato(TEMPORAL_ANA))
    )


# --- registro: datos no válidos ---


@pytest.mark.parametrize(
    ("campo", "datos"),
    [
        *(
            pytest.param("tipo", datos_contrato(TEMPORAL_ANA, tipo=tipo), id=f"ca114-{tipo}")
            for tipo in ("becario", "practicas")
        ),
        *(
            pytest.param(
                campo, sin_campo(datos_contrato(TEMPORAL_ANA), campo), id=f"ca115-sin-{campo}"
            )
            for campo in ("fecha_inicio", "salario_anual", "tipo")
        ),
        *(
            pytest.param(
                campo,
                datos_contrato(TEMPORAL_ANA, **{campo: "2026-02-30"}),
                id=f"ca116-{campo}-que-no-existe",
            )
            for campo in ("fecha_inicio", "fecha_fin")
        ),
        *(
            pytest.param(
                campo,
                datos_contrato(TEMPORAL_ANA, **{campo: valor}),
                id=f"ca117-{campo}-{nombre}",
            )
            for campo in ("fecha_inicio", "fecha_fin")
            for nombre, valor in (
                ("numero", 1782777600),
                ("numero-como-texto", "1782777600"),
                ("con-hora", "2026-06-30T00:00:00"),
            )
        ),
        *(
            pytest.param("fecha_fin", datos, id=f"ca118-{nombre}")
            for nombre, datos in (
                ("temporal-sin-fin", sin_campo(datos_contrato(TEMPORAL_ANA), "fecha_fin")),
                ("temporal-null", datos_contrato(TEMPORAL_ANA, fecha_fin=None)),
                ("practicas-sin-fin", sin_campo(datos_contrato(PRACTICAS_ANA), "fecha_fin")),
                ("practicas-null", datos_contrato(PRACTICAS_ANA, fecha_fin=None)),
            )
        ),
        *(
            pytest.param(
                "fecha_fin",
                datos_contrato(
                    TEMPORAL_ANA,
                    fecha_inicio="2026-06-30",
                    fecha_fin="2026-01-01",
                    tipo=tipo,
                ),
                id=f"ca121-fin-anterior-{tipo}",
            )
            for tipo in ("temporal", "indefinido")
        ),
        *(
            pytest.param(
                "salario_anual",
                datos_contrato(TEMPORAL_ANA, salario_anual=salario),
                id=f"{ca}-salario-{nombre}",
            )
            for ca, nombre, salario in (
                ("ca123", "0", 0),
                ("ca123", "negativo", -1),
                ("ca125", "texto", "24000.5"),
                ("ca125", "true", True),
                ("ca125", "null", None),
            )
        ),
        pytest.param(
            "tipo",
            sin_campo(datos_contrato(TEMPORAL_ANA, tipo="becario"), "fecha_fin"),
            id="ca163-tipo-no-valido-y-sin-fin",
        ),
    ],
)
def test_ca114_115_116_117_118_121_123_125_163_dato_no_valido_da_422_y_no_guarda(
    cliente_con_guardados, campo, datos
):
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = enviar_contrato(cliente_con_guardados, 1, datos)

    comprobar_422_de_un_campo(respuesta, campo)
    assert storage.RUTA_DB.read_bytes() == contenido_antes


@pytest.mark.parametrize(
    ("campo", "datos"),
    [
        *(
            pytest.param(
                "salario_anual",
                alta_con_literal(datos_contrato(TEMPORAL_ANA), "salario_anual", literal),
                id=f"ca124-salario-{literal}",
            )
            for literal in ("NaN", "Infinity", "1e999")
        ),
        pytest.param(
            "tipo",
            datos_contrato(TEMPORAL_ANA, tipo=f"temporal{NO_CODIFICABLE}"),
            id="ca130-tipo-no-codificable",
        ),
        pytest.param(
            "fecha_inicio",
            datos_contrato(TEMPORAL_ANA, fecha_inicio=f"2026-01-01{NO_CODIFICABLE}"),
            id="ca130-fecha-inicio-no-codificable",
        ),
    ],
)
def test_ca124_130_dato_que_no_se_puede_devolver_da_422_reducido_y_no_guarda(
    cliente_con_guardados, campo, datos
):
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = enviar_contrato(cliente_con_guardados, 1, datos)

    comprobar_422_reducido(respuesta, campo)
    assert storage.RUTA_DB.read_bytes() == contenido_antes


def test_ca162_422_avisa_de_todos_los_datos_no_validos(cliente_con_guardados):
    contenido_antes = storage.RUTA_DB.read_bytes()
    datos = datos_contrato(TEMPORAL_ANA, tipo="becario", salario_anual=0)

    respuesta = enviar_contrato(cliente_con_guardados, 1, datos)

    comprobar_422(respuesta)
    campos = sorted(error["loc"] for error in respuesta.json()["detail"])
    assert campos == [["body", "salario_anual"], ["body", "tipo"]]
    assert storage.RUTA_DB.read_bytes() == contenido_antes


# --- registro: fecha de fin ---


@pytest.mark.parametrize(
    ("enviado", "fecha_fin"),
    [
        pytest.param({}, None, id="ca119-sin-fecha-fin"),
        pytest.param({"fecha_fin": None}, None, id="ca119-fecha-fin-null"),
        pytest.param({"fecha_fin": "2027-08-31"}, "2027-08-31", id="ca120-con-fecha-fin"),
    ],
)
def test_ca119_120_fecha_fin_es_opcional_en_un_indefinido(
    cliente_con_guardados, enviado, fecha_fin
):
    respuesta = enviar_contrato(
        cliente_con_guardados, 2, datos_contrato(INDEFINIDO_LUIS, **enviado)
    )

    comprobar_registrado(
        respuesta, INDEFINIDO_LUIS | {"id_contrato": 1, "fecha_fin": fecha_fin}
    )


def test_ca122_contrato_de_un_solo_dia(cliente_con_guardados):
    respuesta = enviar_contrato(
        cliente_con_guardados, 1, datos_contrato(TEMPORAL_ANA, fecha_fin="2026-01-01")
    )

    assert respuesta.status_code == 201, respuesta.text
    assert respuesta.json()["fecha_inicio"] == "2026-01-01"
    assert respuesta.json()["fecha_fin"] == "2026-01-01"


# --- conservación al cambiar empleados ---


def test_ca133_alta_conserva_los_contratos():
    with api_con_contratos(TEMPORAL_ANA, INDEFINIDO_LUIS) as cliente:
        dar_de_alta(cliente, ALTA_EVA)

    assert leer_fichero()["contratos"] == [TEMPORAL_ANA, INDEFINIDO_LUIS]


def test_ca134_actualizacion_conserva_los_contratos():
    with api_con_contratos(TEMPORAL_ANA, INDEFINIDO_LUIS) as cliente:
        respuesta = enviar_actualizacion(
            cliente, 1, datos_actualizacion(ANA, cargo="manager")
        )

    assert respuesta.status_code == 200, respuesta.text
    assert leer_fichero()["contratos"] == [TEMPORAL_ANA, INDEFINIDO_LUIS]


def test_ca135_baja_conserva_los_contratos():
    with api_con_contratos(TEMPORAL_ANA, INDEFINIDO_LUIS) as cliente:
        respuesta = cliente.delete("/empleados/1")

    assert respuesta.status_code == 200, respuesta.text
    assert leer_fichero()["contratos"] == [TEMPORAL_ANA, INDEFINIDO_LUIS]


# --- listado ---


def test_ca140_listado_solo_contiene_los_contratos_del_empleado(cliente_con_guardados):
    for contrato in (TEMPORAL_ANA, INDEFINIDO_LUIS, PRACTICAS_ANA):
        registrar_contrato(cliente_con_guardados, contrato)

    respuesta = cliente_con_guardados.get("/empleados/1/contratos")

    comprobar_listado(respuesta, [TEMPORAL_ANA, PRACTICAS_ANA])


def test_ca141_listado_vacio_si_no_hay_contratos(cliente_con_guardados):
    comprobar_listado(cliente_con_guardados.get("/empleados/1/contratos"), [])


def test_ca142_listado_de_un_id_inexistente_da_404(cliente_con_guardados):
    respuesta = cliente_con_guardados.get("/empleados/4/contratos")

    assert respuesta.status_code == 404
    assert respuesta.json() == NO_ENCONTRADO


def test_ca143_listado_ordenado_por_id_contrato():
    with api_con_contratos(PRACTICAS_ANA, TEMPORAL_ANA, INDEFINIDO_ANA) as cliente:
        respuesta = cliente.get("/empleados/1/contratos")

    comprobar_listado(respuesta, [TEMPORAL_ANA, INDEFINIDO_ANA, PRACTICAS_ANA])


@pytest.mark.parametrize(
    "id_empleado",
    [pytest.param(1, id="ca144-existe"), pytest.param(4, id="ca145-no-existe")],
)
def test_ca144_145_parametro_desconocido_da_422(cliente_con_guardados, id_empleado):
    respuesta = cliente_con_guardados.get(
        f"/empleados/{id_empleado}/contratos", params={"tipo": "temporal"}
    )

    comprobar_422_de_un_parametro(respuesta, "tipo")


def test_ca146_listado_de_un_empleado_de_baja():
    with api_con_contratos(TEMPORAL_MARTA) as cliente:
        respuesta = cliente.get("/empleados/3/contratos")

    comprobar_listado(respuesta, [TEMPORAL_MARTA])


# --- listado: vencidos ---

VENCIDO_HACE_UN_ANO = TEMPORAL_ANA | {
    "fecha_inicio": "2025-01-01",
    "fecha_fin": "2025-10-01",
}
PRACTICAS_VENCIDAS = PRACTICAS_ANA | {"fecha_fin": "2026-09-30"}


@pytest.mark.parametrize(
    ("contratos", "id_empleado", "consulta", "esperados"),
    [
        pytest.param(
            [VENCIDO_HACE_UN_ANO, PRACTICAS_ANA | {"fecha_fin": "2027-10-01"}],
            1,
            {"vencidos": "true"},
            [VENCIDO_HACE_UN_ANO],
            id="ca147-solo-los-vencidos",
        ),
        pytest.param(
            [PRACTICAS_ANA], 1, {"vencidos": "true"}, [], id="ca148-ninguno-vencido"
        ),
        pytest.param(
            [INDEFINIDO_LUIS], 2, {"vencidos": "true"}, [], id="ca153-sin-fecha-fin"
        ),
        pytest.param(
            [TEMPORAL_ANA, INDEFINIDO_ANA, PRACTICAS_ANA],
            1,
            {"vencidos": "false"},
            [INDEFINIDO_ANA, PRACTICAS_ANA],
            id="ca154-solo-los-no-vencidos",
        ),
        pytest.param(
            [TEMPORAL_ANA, INDEFINIDO_ANA, PRACTICAS_ANA],
            1,
            {},
            [TEMPORAL_ANA, INDEFINIDO_ANA, PRACTICAS_ANA],
            id="ca155-sin-filtro",
        ),
        pytest.param(
            [PRACTICAS_VENCIDAS, INDEFINIDO_ANA, TEMPORAL_ANA],
            1,
            {"vencidos": "true"},
            [TEMPORAL_ANA, PRACTICAS_VENCIDAS],
            id="ca156-ordena-por-id",
        ),
        pytest.param(
            [TEMPORAL_ANA, PRACTICAS_ANA],
            1,
            {"vencidos": "1"},
            [TEMPORAL_ANA],
            id="ca160-admite-1",
        ),
        pytest.param(
            [TEMPORAL_ANA, PRACTICAS_ANA],
            1,
            {"vencidos": "0"},
            [PRACTICAS_ANA],
            id="ca160-admite-0",
        ),
        pytest.param(
            [TEMPORAL_MARTA],
            3,
            {"vencidos": "true"},
            [TEMPORAL_MARTA],
            id="ca161-empleado-de-baja",
        ),
    ],
)
def test_ca147_148_153_154_155_156_160_161_filtro_vencidos(
    monkeypatch, contratos, id_empleado, consulta, esperados
):
    fijar_hoy(monkeypatch, "2026-10-01")

    with api_con_contratos(*contratos) as cliente:
        respuesta = cliente.get(f"/empleados/{id_empleado}/contratos", params=consulta)

    comprobar_listado(respuesta, esperados)


def test_ca159_vencidos_repetido_usa_el_ultimo_valor(monkeypatch):
    fijar_hoy(monkeypatch, "2026-10-01")

    with api_con_contratos(TEMPORAL_ANA, PRACTICAS_ANA) as cliente:
        respuesta = cliente.get(
            "/empleados/1/contratos", params={"vencidos": ["true", "false"]}
        )

    assert respuesta.request.url.query == b"vencidos=true&vencidos=false"
    comprobar_listado(respuesta, [PRACTICAS_ANA])


def test_ca150_el_que_termina_hoy_no_esta_vencido(monkeypatch):
    fijar_hoy(monkeypatch, "2026-07-01")
    termina_hoy = PRACTICAS_ANA | {"fecha_fin": "2026-07-01"}

    with api_con_contratos(TEMPORAL_ANA, termina_hoy) as cliente:
        respuesta = cliente.get("/empleados/1/contratos", params={"vencidos": "true"})

    comprobar_listado(respuesta, [TEMPORAL_ANA])


def test_ca151_hoy_se_toma_en_cada_consulta(monkeypatch):
    fijar_hoy(monkeypatch, "2026-06-30")

    with api_con_contratos(TEMPORAL_ANA) as cliente:
        primera = cliente.get("/empleados/1/contratos", params={"vencidos": "true"})
        fijar_hoy(monkeypatch, "2026-07-01")
        segunda = cliente.get("/empleados/1/contratos", params={"vencidos": "true"})

    comprobar_listado(primera, [])
    comprobar_listado(segunda, [TEMPORAL_ANA])


def test_ca152_hoy_es_la_fecha_local_del_equipo():
    assert hasattr(storage, "hoy"), "storage.hoy no existe"

    antes = date.today()
    hoy = storage.hoy()
    despues = date.today()

    assert type(hoy) is date
    assert antes <= hoy <= despues


def test_ca149_vencidos_de_un_id_inexistente_da_404(monkeypatch, cliente_con_guardados):
    fijar_hoy(monkeypatch, "2026-10-01")

    respuesta = cliente_con_guardados.get(
        "/empleados/4/contratos", params={"vencidos": "true"}
    )

    assert respuesta.status_code == 404
    assert respuesta.json() == NO_ENCONTRADO


@pytest.mark.parametrize(
    ("consulta", "parametro"),
    [
        pytest.param(
            {"vencidos": "true", "tipo": "temporal"}, "tipo", id="ca157-otro-parametro"
        ),
        pytest.param({"vencidos": "quizás"}, "vencidos", id="ca158-no-valido"),
        pytest.param({"vencidos": ""}, "vencidos", id="ca158-vacio"),
    ],
)
def test_ca157_158_consulta_no_valida_da_422(monkeypatch, consulta, parametro):
    fijar_hoy(monkeypatch, "2026-10-01")

    with api_con_contratos(TEMPORAL_ANA) as cliente:
        respuesta = cliente.get("/empleados/1/contratos", params=consulta)

    comprobar_422_de_un_parametro(respuesta, parametro)


def test_ca165_vencidos_no_valido_prevalece_sobre_id_inexistente(
    monkeypatch, cliente_con_guardados
):
    fijar_hoy(monkeypatch, "2026-10-01")

    respuesta = cliente_con_guardados.get(
        "/empleados/4/contratos", params={"vencidos": "quizás"}
    )

    comprobar_422_de_un_parametro(respuesta, "vencidos")


# --- listado: anulados ---

INDEFINIDO_ANA_ANULADO = anulado(INDEFINIDO_ANA)
UNO_ANULADO = [anulado(TEMPORAL_ANA), PRACTICAS_ANA]
DOS_ANULADOS = [anulado(TEMPORAL_ANA), INDEFINIDO_ANA_ANULADO, PRACTICAS_VENCIDAS]


@pytest.mark.parametrize(
    ("contratos", "consulta", "esperados"),
    [
        pytest.param([anulado(TEMPORAL_ANA)], {}, [], id="ca209-sin-filtro"),
        pytest.param(
            [anulado(TEMPORAL_ANA)], {"vencidos": "true"}, [], id="ca209-vencidos"
        ),
        pytest.param(
            [anulado(TEMPORAL_ANA)], {"vencidos": "false"}, [], id="ca209-no-vencidos"
        ),
        pytest.param(
            UNO_ANULADO, {"anulados": "true"}, [anulado(TEMPORAL_ANA)], id="ca210-anulados"
        ),
        pytest.param(
            UNO_ANULADO, {"anulados": "false"}, [PRACTICAS_ANA], id="ca211-no-anulados"
        ),
        pytest.param(UNO_ANULADO, {}, [PRACTICAS_ANA], id="ca211-sin-filtro"),
        pytest.param(
            [TEMPORAL_ANA, PRACTICAS_ANA],
            {},
            [TEMPORAL_ANA, PRACTICAS_ANA],
            id="ca212-sin-filtro",
        ),
        pytest.param(
            [TEMPORAL_ANA, PRACTICAS_ANA],
            {"vencidos": "true"},
            [TEMPORAL_ANA],
            id="ca212-vencidos",
        ),
        pytest.param(
            [TEMPORAL_ANA, PRACTICAS_ANA],
            {"vencidos": "false"},
            [PRACTICAS_ANA],
            id="ca212-no-vencidos",
        ),
        pytest.param(
            DOS_ANULADOS,
            {"anulados": "true", "vencidos": "true"},
            [anulado(TEMPORAL_ANA)],
            id="ca213-anulados-vencidos",
        ),
        pytest.param(
            DOS_ANULADOS,
            {"anulados": "true", "vencidos": "false"},
            [INDEFINIDO_ANA_ANULADO],
            id="ca213-anulados-no-vencidos",
        ),
        pytest.param(
            DOS_ANULADOS, {"vencidos": "true"}, [PRACTICAS_VENCIDAS], id="ca213-vencidos"
        ),
        pytest.param(DOS_ANULADOS, {"vencidos": "false"}, [], id="ca213-no-vencidos"),
        pytest.param(
            UNO_ANULADO, {"anulados": "1"}, [anulado(TEMPORAL_ANA)], id="ca216-admite-1"
        ),
        pytest.param(UNO_ANULADO, {"anulados": "0"}, [PRACTICAS_ANA], id="ca216-admite-0"),
    ],
)
def test_ca209_210_211_212_213_216_filtro_anulados(
    monkeypatch, contratos, consulta, esperados
):
    fijar_hoy(monkeypatch, "2026-10-01")

    with api_con_contratos(*contratos) as cliente:
        respuesta = cliente.get("/empleados/1/contratos", params=consulta)

    comprobar_listado(respuesta, esperados)


@pytest.mark.parametrize(
    ("contratos", "id_empleado", "consulta", "parametro"),
    [
        pytest.param(
            [TEMPORAL_ANA], 1, {"anulados": "quizás"}, "anulados", id="ca214-no-valido"
        ),
        pytest.param([TEMPORAL_ANA], 1, {"anulados": ""}, "anulados", id="ca214-vacio"),
        pytest.param(
            [], 4, {"anulados": "quizás"}, "anulados", id="ca217-empleado-inexistente"
        ),
        pytest.param(
            [TEMPORAL_ANA],
            1,
            {"anulados": "true", "tipo": "temporal"},
            "tipo",
            id="ca218-otro-parametro",
        ),
    ],
)
def test_ca214_217_218_consulta_no_valida_con_anulados_da_422(
    monkeypatch, contratos, id_empleado, consulta, parametro
):
    fijar_hoy(monkeypatch, "2026-10-01")

    with api_con_contratos(*contratos) as cliente:
        respuesta = cliente.get(f"/empleados/{id_empleado}/contratos", params=consulta)

    comprobar_422_de_un_parametro(respuesta, parametro)


def test_ca215_anulados_repetido_usa_el_ultimo_valor(monkeypatch):
    fijar_hoy(monkeypatch, "2026-10-01")

    with api_con_contratos(*UNO_ANULADO) as cliente:
        respuesta = cliente.get(
            "/empleados/1/contratos", params={"anulados": ["true", "false"]}
        )

    assert respuesta.request.url.query == b"anulados=true&anulados=false"
    comprobar_listado(respuesta, [PRACTICAS_ANA])


# --- consulta de un contrato ---


@pytest.mark.parametrize(
    "contrato",
    [
        pytest.param(TEMPORAL_ANA, id="ca168-temporal"),
        pytest.param(TEMPORAL_MARTA, id="ca170-empleado-de-baja"),
        pytest.param(INDEFINIDO_LUIS, id="ca171-sin-fecha-fin"),
    ],
)
def test_ca168_170_171_consulta_devuelve_el_contrato(cliente_con_contratos, contrato):
    respuesta = cliente_con_contratos.get(f"/contratos/{contrato['id_contrato']}")

    comprobar_contrato(respuesta, contrato)


@pytest.mark.parametrize(
    "id_contrato",
    [
        pytest.param(5, id="ca169-inexistente"),
        pytest.param(0, id="ca169-cero"),
        pytest.param(-1, id="ca169-negativo"),
    ],
)
def test_ca169_consulta_de_un_contrato_inexistente_da_404(
    cliente_con_contratos, id_contrato
):
    comprobar_contrato_no_encontrado(
        cliente_con_contratos.get(f"/contratos/{id_contrato}")
    )


def test_ca172_consulta_con_id_no_entero_da_422(cliente_con_contratos):
    comprobar_422_de_la_ruta(cliente_con_contratos.get("/contratos/abc"))


def test_ca278_consulta_ignora_los_parametros(cliente_con_contratos):
    respuesta = cliente_con_contratos.get("/contratos/1", params={"tipo": "temporal"})

    comprobar_contrato(respuesta, TEMPORAL_ANA)


# --- corrección ---

TEMPORAL_ANA_CORREGIDO = TEMPORAL_ANA | {"salario_anual": 26000}


def test_ca173_correccion_devuelve_y_conserva_los_datos_nuevos(cliente_con_contratos):
    corregir_contrato(cliente_con_contratos, TEMPORAL_ANA, salario_anual=26000)

    comprobar_contrato(cliente_con_contratos.get("/contratos/1"), TEMPORAL_ANA_CORREGIDO)


def test_ca174_correccion_sustituye_los_cuatro_datos(cliente_con_contratos):
    datos = {
        "fecha_inicio": "2026-02-01",
        "fecha_fin": "2026-08-31",
        "salario_anual": 26000.555,
        "tipo": "prácticas",
    }

    respuesta = enviar_correccion(cliente_con_contratos, 1, datos)

    comprobar_contrato(respuesta, {"id_contrato": 1, "id_empleado": 1} | datos)


def test_ca175_correccion_se_guarda_en_el_fichero_sin_parar_la_api(cliente_con_contratos):
    corregir_contrato(cliente_con_contratos, TEMPORAL_ANA, salario_anual=26000)

    assert leer_fichero() == {
        "empleados": [ANA, LUIS, MARTA],
        "contratos": [
            TEMPORAL_ANA_CORREGIDO,
            INDEFINIDO_LUIS,
            PRACTICAS_ANA,
            TEMPORAL_MARTA,
        ],
    }


def test_ca176_correccion_se_conserva_al_volver_a_arrancar():
    with api_con_contratos(*CUATRO_CONTRATOS) as cliente:
        corregir_contrato(cliente, TEMPORAL_ANA, salario_anual=26000)
    storage.reset()

    with TestClient(app) as cliente:
        respuesta = cliente.get("/contratos/1")

    comprobar_contrato(respuesta, TEMPORAL_ANA_CORREGIDO)


@pytest.mark.parametrize(
    ("campo", "datos"),
    [
        *(
            pytest.param(
                campo, sin_campo(datos_contrato(TEMPORAL_ANA), campo), id=f"ca177-sin-{campo}"
            )
            for campo in ("fecha_inicio", "salario_anual", "tipo")
        ),
        *(
            pytest.param(
                campo,
                datos_contrato(TEMPORAL_ANA, **{campo: valor}),
                id=f"{ca}-{campo}-{caso}",
            )
            for ca, campo, caso, valor in (
                ("ca178", "tipo", "becario", "becario"),
                ("ca178", "tipo", "practicas-sin-tilde", "practicas"),
                ("ca178", "salario_anual", "0", 0),
                ("ca178", "salario_anual", "negativo", -1),
                ("ca178", "fecha_inicio", "que-no-existe", "2026-02-30"),
                ("ca178", "fecha_fin", "que-no-existe", "2026-02-30"),
                ("ca179", "fecha_fin", "anterior-al-inicio", "2025-12-31"),
                ("ca179", "fecha_fin", "null", None),
                ("ca180", "fecha_fin", "numero", 1782777600),
                ("ca180", "fecha_fin", "con-hora", "2026-06-30T00:00:00"),
                ("ca180", "salario_anual", "texto", "24000.5"),
                ("ca180", "salario_anual", "true", True),
                ("ca180", "salario_anual", "null", None),
            )
        ),
        pytest.param(
            "fecha_fin",
            sin_campo(datos_contrato(TEMPORAL_ANA), "fecha_fin"),
            id="ca179-sin-fecha_fin",
        ),
    ],
)
def test_ca177_178_179_180_correccion_no_valida_da_422_y_no_cambia_nada(
    cliente_con_contratos, campo, datos
):
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = enviar_correccion(cliente_con_contratos, 1, datos)

    comprobar_422_de_un_campo(respuesta, campo)
    comprobar_contrato_como_estaba(cliente_con_contratos, TEMPORAL_ANA, contenido_antes)


@pytest.mark.parametrize(
    ("campo", "datos"),
    [
        pytest.param(
            "salario_anual",
            alta_con_literal(datos_contrato(TEMPORAL_ANA), "salario_anual", "NaN"),
            id="ca181-salario-nan",
        ),
        pytest.param(
            "tipo",
            datos_contrato(TEMPORAL_ANA, tipo=f"temporal{NO_CODIFICABLE}"),
            id="ca181-tipo-no-codificable",
        ),
    ],
)
def test_ca181_correccion_que_no_se_puede_devolver_da_422_reducido(
    cliente_con_contratos, campo, datos
):
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = enviar_correccion(cliente_con_contratos, 1, datos)

    comprobar_422_reducido(respuesta, campo)
    comprobar_contrato_como_estaba(cliente_con_contratos, TEMPORAL_ANA, contenido_antes)


def test_ca182_cuerpo_ilegible_prevalece_sobre_contrato_inexistente(cliente_con_contratos):
    respuesta = enviar_correccion(cliente_con_contratos, 5, b'{"tipo":"\xff"}')

    assert respuesta.status_code == 400, respuesta.text
    assert respuesta.json() == CUERPO_ILEGIBLE


@pytest.mark.parametrize(
    "fecha_fin",
    [
        pytest.param({}, id="ca183-sin-fecha-fin"),
        pytest.param({"fecha_fin": None}, id="ca183-fecha-fin-null"),
    ],
)
def test_ca183_corregir_a_indefinido_quita_la_fecha_de_fin(
    cliente_con_contratos, fecha_fin
):
    datos = sin_campo(datos_contrato(TEMPORAL_ANA, tipo="indefinido"), "fecha_fin")
    esperado = TEMPORAL_ANA | {"tipo": "indefinido", "fecha_fin": None}

    respuesta = enviar_correccion(cliente_con_contratos, 1, datos | fecha_fin)

    comprobar_contrato(respuesta, esperado)
    comprobar_contrato(cliente_con_contratos.get("/contratos/1"), esperado)


def test_ca184_corregir_un_contrato_inexistente_da_404_y_no_crea_nada(
    cliente_con_contratos,
):
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = enviar_correccion(cliente_con_contratos, 5, datos_contrato(TEMPORAL_ANA))

    comprobar_contrato_no_encontrado(respuesta)
    comprobar_contrato_no_encontrado(cliente_con_contratos.get("/contratos/5"))
    assert storage.RUTA_DB.read_bytes() == contenido_antes


def test_ca185_datos_no_validos_prevalecen_sobre_contrato_inexistente(
    cliente_con_contratos,
):
    datos = datos_contrato(TEMPORAL_ANA, tipo="becario", salario_anual=0)

    respuesta = enviar_correccion(cliente_con_contratos, 5, datos)

    comprobar_422_de_varios(respuesta, ["body", "tipo"], ["body", "salario_anual"])


def test_ca186_correccion_ignora_los_ids_del_cuerpo(cliente_con_contratos):
    datos = datos_contrato(
        TEMPORAL_ANA, salario_anual=26000, id_contrato=50, id_empleado=2
    )

    respuesta = enviar_correccion(cliente_con_contratos, 1, datos)

    comprobar_contrato(respuesta, TEMPORAL_ANA_CORREGIDO)
    comprobar_contrato_no_encontrado(cliente_con_contratos.get("/contratos/50"))


def test_ca187_correccion_ignora_campos_desconocidos(cliente_con_contratos):
    datos = datos_contrato(TEMPORAL_ANA, salario_anual=26000, departamento="Ventas")

    respuesta = enviar_correccion(cliente_con_contratos, 1, datos)

    comprobar_contrato(respuesta, TEMPORAL_ANA_CORREGIDO)
    assert "departamento" not in storage.RUTA_DB.read_text(encoding="utf-8")


def test_ca188_correccion_admite_que_el_contrato_quede_solapado():
    sin_solape = PRACTICAS_ANA | {"fecha_inicio": "2026-07-01"}

    with api_con_contratos(TEMPORAL_ANA, sin_solape) as cliente:
        respuesta = enviar_correccion(cliente, 3, datos_contrato(PRACTICAS_ANA))

    comprobar_contrato(respuesta, PRACTICAS_ANA)


def test_ca189_correccion_con_el_empleado_de_baja_no_lo_cambia(cliente_con_contratos):
    corregir_contrato(cliente_con_contratos, TEMPORAL_MARTA, salario_anual=22000)

    comprobar_empleado(cliente_con_contratos.get("/empleados/3"), MARTA)


def test_ca190_correccion_con_guardado_fallido_da_500_y_no_cambia_nada(
    cliente_con_contratos,
):
    contenido_antes = storage.RUTA_DB.read_bytes()
    datos = datos_contrato(TEMPORAL_ANA, salario_anual=26000)

    with guardado_que_falla():
        respuesta = enviar_correccion(cliente_con_contratos, 1, datos)

    assert respuesta.status_code == 500, respuesta.text
    comprobar_contrato_como_estaba(cliente_con_contratos, TEMPORAL_ANA, contenido_antes)


def test_ca191_correccion_con_id_no_entero_da_422(cliente_con_contratos):
    comprobar_422_de_la_ruta(
        enviar_correccion(cliente_con_contratos, "abc", datos_contrato(TEMPORAL_ANA))
    )


# --- anulación ---


def test_ca192_anulacion_devuelve_y_conserva_el_contrato_anulado(cliente_con_contratos):
    anular_contrato(cliente_con_contratos, TEMPORAL_ANA)

    respuesta = cliente_con_contratos.get("/contratos/1")

    comprobar_contrato(respuesta, anulado(TEMPORAL_ANA))
    # `1 == True` en Python: la marca tiene que ser el booleano JSON.
    assert respuesta.json()["anulado"] is True


def test_ca193_anulacion_se_guarda_en_el_fichero_sin_parar_la_api(cliente_con_contratos):
    anular_contrato(cliente_con_contratos, TEMPORAL_ANA)

    assert leer_fichero() == {
        "empleados": [ANA, LUIS, MARTA],
        "contratos": [
            anulado(TEMPORAL_ANA),
            INDEFINIDO_LUIS,
            PRACTICAS_ANA,
            TEMPORAL_MARTA,
        ],
    }


def test_ca194_anulacion_se_conserva_al_volver_a_arrancar():
    with api_con_contratos(*CUATRO_CONTRATOS) as cliente:
        anular_contrato(cliente, TEMPORAL_ANA)
    storage.reset()

    with TestClient(app) as cliente:
        respuesta = cliente.get("/contratos/1")

    comprobar_contrato(respuesta, anulado(TEMPORAL_ANA))


def test_ca195_anular_un_contrato_inexistente_da_404_y_no_cambia_nada(
    cliente_con_contratos,
):
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = cliente_con_contratos.delete("/contratos/5")

    comprobar_contrato_no_encontrado(respuesta)
    assert storage.RUTA_DB.read_bytes() == contenido_antes


def test_ca196_anular_un_contrato_ya_anulado_se_acepta(cliente_con_contratos):
    anular_contrato(cliente_con_contratos, TEMPORAL_ANA)

    anular_contrato(cliente_con_contratos, TEMPORAL_ANA)

    comprobar_contrato(cliente_con_contratos.get("/contratos/1"), anulado(TEMPORAL_ANA))


def test_ca197_id_de_un_contrato_anulado_no_se_reutiliza():
    with api_con_contratos(TEMPORAL_ANA, INDEFINIDO_LUIS) as cliente:
        anular_contrato(cliente, INDEFINIDO_LUIS)

        nuevo = registrar_contrato(cliente, PRACTICAS_ANA)

    assert nuevo["id_contrato"] == 3


def test_ca198_anulacion_con_el_empleado_de_baja_no_lo_cambia(cliente_con_contratos):
    anular_contrato(cliente_con_contratos, TEMPORAL_MARTA)

    comprobar_empleado(cliente_con_contratos.get("/empleados/3"), MARTA)


def test_ca199_anulacion_con_guardado_fallido_da_500_y_no_cambia_nada(
    cliente_con_contratos,
):
    contenido_antes = storage.RUTA_DB.read_bytes()

    with guardado_que_falla():
        respuesta = cliente_con_contratos.delete("/contratos/1")

    assert respuesta.status_code == 500, respuesta.text
    comprobar_contrato_como_estaba(cliente_con_contratos, TEMPORAL_ANA, contenido_antes)


def test_ca200_anulacion_con_id_no_entero_da_422(cliente_con_contratos):
    comprobar_422_de_la_ruta(cliente_con_contratos.delete("/contratos/abc"))


@pytest.mark.parametrize(
    "cambios",
    [
        pytest.param({"salario_anual": 26000}, id="ca201-otro-salario"),
        pytest.param({"anulado": False}, id="ca203-anulado-false"),
    ],
)
def test_ca201_203_corregir_un_contrato_anulado_da_409_y_no_cambia_nada(
    cliente_con_contratos, cambios
):
    anular_contrato(cliente_con_contratos, TEMPORAL_ANA)
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = enviar_correccion(
        cliente_con_contratos, 1, datos_contrato(TEMPORAL_ANA, **cambios)
    )

    assert respuesta.status_code == 409, respuesta.text
    assert respuesta.json() == CONTRATO_ANULADO
    comprobar_contrato_como_estaba(
        cliente_con_contratos, anulado(TEMPORAL_ANA), contenido_antes
    )


def test_ca202_datos_no_validos_prevalecen_sobre_contrato_anulado(cliente_con_contratos):
    anular_contrato(cliente_con_contratos, TEMPORAL_ANA)
    contenido_antes = storage.RUTA_DB.read_bytes()

    respuesta = enviar_correccion(
        cliente_con_contratos, 1, datos_contrato(TEMPORAL_ANA, salario_anual=0)
    )

    comprobar_422_de_un_campo(respuesta, "salario_anual")
    comprobar_contrato_como_estaba(
        cliente_con_contratos, anulado(TEMPORAL_ANA), contenido_antes
    )


@pytest.mark.parametrize(
    "marca", [pytest.param(True, id="ca204-true"), pytest.param("quizás", id="ca204-texto")]
)
def test_ca204_correccion_ignora_anulado(cliente_con_contratos, marca):
    esperado = PRACTICAS_ANA | {"salario_anual": 19000}

    respuesta = enviar_correccion(
        cliente_con_contratos,
        3,
        datos_contrato(PRACTICAS_ANA, salario_anual=19000, anulado=marca),
    )

    comprobar_contrato(respuesta, esperado)
    comprobar_contrato(cliente_con_contratos.get("/contratos/3"), esperado)
    assert "anulado" not in storage.RUTA_DB.read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "marca", [pytest.param(True, id="ca205-true"), pytest.param("quizás", id="ca205-texto")]
)
def test_ca205_registro_ignora_anulado(cliente_con_guardados, marca):
    respuesta = enviar_contrato(
        cliente_con_guardados, 1, datos_contrato(TEMPORAL_ANA, anulado=marca)
    )

    comprobar_registrado(respuesta, TEMPORAL_ANA)
    assert leer_fichero()["contratos"] == [TEMPORAL_ANA]


def test_ca206_marca_del_fichero_se_ve_al_consultar():
    with api_con_contratos(anulado(TEMPORAL_ANA)) as cliente:
        respuesta = cliente.get("/contratos/1")

    comprobar_contrato(respuesta, anulado(TEMPORAL_ANA))


@pytest.mark.parametrize(
    ("peticion", "codigo"),
    [
        pytest.param(
            lambda cliente: cliente.post("/empleados", json=ALTA_EVA), 201, id="ca207-alta"
        ),
        pytest.param(
            lambda cliente: enviar_actualizacion(
                cliente, 1, datos_actualizacion(ANA, cargo="manager")
            ),
            200,
            id="ca207-actualizacion",
        ),
        pytest.param(lambda cliente: cliente.delete("/empleados/1"), 200, id="ca207-baja"),
    ],
)
def test_ca207_cambiar_empleados_conserva_los_anulados(peticion, codigo):
    contratos = [anulado(TEMPORAL_ANA), INDEFINIDO_LUIS]

    with api_con_contratos(*contratos) as cliente:
        respuesta = peticion(cliente)

    assert respuesta.status_code == codigo, respuesta.text
    assert leer_fichero()["contratos"] == contratos


@pytest.mark.parametrize(
    ("peticion", "codigo"),
    [
        pytest.param(
            lambda cliente: enviar_contrato(cliente, 1, datos_contrato(PRACTICAS_ANA)),
            201,
            id="ca208-registro",
        ),
        pytest.param(
            lambda cliente: enviar_correccion(
                cliente, 2, datos_contrato(INDEFINIDO_LUIS, salario_anual=31000)
            ),
            200,
            id="ca208-correccion",
        ),
        pytest.param(lambda cliente: cliente.delete("/contratos/2"), 200, id="ca208-anulacion"),
    ],
)
def test_ca208_cambiar_otros_contratos_conserva_los_anulados(peticion, codigo):
    with api_con_contratos(anulado(TEMPORAL_ANA), INDEFINIDO_LUIS) as cliente:
        respuesta = peticion(cliente)

    assert respuesta.status_code == codigo, respuesta.text
    assert leer_fichero()["contratos"][0] == anulado(TEMPORAL_ANA)


# --- contratos que terminan entre dos fechas ---

JUNIO_Y_JULIO = {"fin_desde": "2026-06-01", "fin_hasta": "2026-07-31"}
ANA_Y_LUIS = [TEMPORAL_ANA, TEMPORAL_LUIS]
LUIS_EN_JULIO = TEMPORAL_LUIS | {"fecha_fin": "2026-07-15"}
ANULADO_Y_LUIS_EN_JULIO = [anulado(TEMPORAL_ANA), LUIS_EN_JULIO]


@pytest.mark.parametrize(
    ("contratos", "consulta", "esperados"),
    [
        pytest.param(ANA_Y_LUIS, JUNIO_Y_JULIO, [TEMPORAL_ANA], id="ca225-entre-las-dos"),
        pytest.param(
            ANA_Y_LUIS,
            JUNIO_Y_JULIO | {"fin_desde": "2026-06-30"},
            [TEMPORAL_ANA],
            id="ca226-termina-en-fin-desde",
        ),
        pytest.param(
            ANA_Y_LUIS,
            JUNIO_Y_JULIO | {"fin_hasta": "2026-06-30"},
            [TEMPORAL_ANA],
            id="ca226-termina-en-fin-hasta",
        ),
        pytest.param(
            ANA_Y_LUIS,
            {"fin_desde": "2026-06-30", "fin_hasta": "2026-06-30"},
            [TEMPORAL_ANA],
            id="ca227-un-solo-dia",
        ),
        pytest.param(
            [TEMPORAL_MARTA],
            {"fin_desde": "2025-12-01", "fin_hasta": "2025-12-31"},
            [TEMPORAL_MARTA],
            id="ca228-empleado-de-baja",
        ),
        pytest.param(
            [INDEFINIDO_LUIS],
            {"fin_desde": "0001-01-01", "fin_hasta": "9999-12-31"},
            [],
            id="ca229-sin-fecha-fin",
        ),
        pytest.param(
            ANA_Y_LUIS,
            {"fin_desde": "2027-01-01", "fin_hasta": "2027-12-31"},
            [],
            id="ca230-ninguno",
        ),
        pytest.param(
            [PRACTICAS_ANA, TEMPORAL_LUIS, TEMPORAL_ANA],
            {"fin_desde": "2026-01-01", "fin_hasta": "2026-12-31"},
            [TEMPORAL_ANA, TEMPORAL_LUIS, PRACTICAS_ANA],
            id="ca233-ordena-por-id",
        ),
        pytest.param(
            [anulado(TEMPORAL_ANA), TEMPORAL_LUIS],
            JUNIO_Y_JULIO,
            [],
            id="ca236-sin-filtro",
        ),
        pytest.param(
            [anulado(TEMPORAL_ANA), TEMPORAL_LUIS],
            JUNIO_Y_JULIO | {"anulados": "false"},
            [],
            id="ca236-no-anulados",
        ),
        pytest.param(
            ANULADO_Y_LUIS_EN_JULIO,
            JUNIO_Y_JULIO | {"anulados": "true"},
            [anulado(TEMPORAL_ANA)],
            id="ca239-anulados",
        ),
        pytest.param(
            ANULADO_Y_LUIS_EN_JULIO,
            JUNIO_Y_JULIO | {"anulados": "1"},
            [anulado(TEMPORAL_ANA)],
            id="ca240-admite-1",
        ),
        pytest.param(
            ANULADO_Y_LUIS_EN_JULIO,
            JUNIO_Y_JULIO | {"anulados": "0"},
            [LUIS_EN_JULIO],
            id="ca240-admite-0",
        ),
    ],
)
def test_ca225_226_227_228_229_230_233_236_239_240_terminan_entre_dos_fechas(
    contratos, consulta, esperados
):
    with api_con_contratos(*contratos) as cliente:
        respuesta = cliente.get("/contratos", params=consulta)

    comprobar_listado(respuesta, esperados)


@pytest.mark.parametrize(
    ("consulta", "parametro"),
    [
        pytest.param(
            {"fin_desde": "2026-07-31", "fin_hasta": "2026-06-01"},
            "fin_hasta",
            id="ca231-fechas-al-reves",
        ),
        *(
            pytest.param(
                JUNIO_Y_JULIO | {fecha: valor}, fecha, id=f"ca232-{fecha}-{caso}"
            )
            for fecha in ("fin_desde", "fin_hasta")
            for caso, valor in (
                ("que-no-existe", "2026-02-30"),
                ("vacia", ""),
                ("numero", "1782777600"),
                ("con-hora", "2026-06-30T00:00:00"),
                ("otro-orden", "30-06-2026"),
            )
        ),
        pytest.param(JUNIO_Y_JULIO | {"tipo": "temporal"}, "tipo", id="ca234-tipo"),
        pytest.param(JUNIO_Y_JULIO | {"vencidos": "true"}, "vencidos", id="ca234-vencidos"),
        pytest.param({"fin_hasta": "2026-07-31"}, "fin_desde", id="ca237-sin-fin-desde"),
        pytest.param({"fin_desde": "2026-06-01"}, "fin_hasta", id="ca237-sin-fin-hasta"),
        pytest.param(
            JUNIO_Y_JULIO | {"anulados": "quizás"}, "anulados", id="ca241-no-valido"
        ),
        pytest.param(JUNIO_Y_JULIO | {"anulados": ""}, "anulados", id="ca241-vacio"),
    ],
)
def test_ca231_232_234_237_241_consulta_entre_fechas_no_valida_da_422(consulta, parametro):
    with api_con_contratos(*ANA_Y_LUIS) as cliente:
        respuesta = cliente.get("/contratos", params=consulta)

    comprobar_422_de_un_parametro(respuesta, parametro)


@pytest.mark.parametrize(
    "consulta",
    [
        pytest.param({}, id="ca238-sin-parametros"),
        pytest.param({"fin_hasta": "2026-02-30"}, id="ca243-falta-una-y-la-otra-no-existe"),
    ],
)
def test_ca238_243_422_avisa_de_las_dos_fechas(consulta):
    with api_con_contratos(*ANA_Y_LUIS) as cliente:
        respuesta = cliente.get("/contratos", params=consulta)

    comprobar_422_de_varios(respuesta, ["query", "fin_desde"], ["query", "fin_hasta"])


def test_ca235_fechas_repetidas_usan_el_ultimo_valor():
    with api_con_contratos(*ANA_Y_LUIS) as cliente:
        respuesta = cliente.get(
            "/contratos",
            params={
                "fin_desde": ["2026-12-01", "2026-06-01"],
                "fin_hasta": ["2026-12-31", "2026-07-31"],
            },
        )

    assert respuesta.request.url.query == (
        b"fin_desde=2026-12-01&fin_desde=2026-06-01"
        b"&fin_hasta=2026-12-31&fin_hasta=2026-07-31"
    )
    comprobar_listado(respuesta, [TEMPORAL_ANA])


def test_ca242_anulados_repetido_entre_fechas_usa_el_ultimo_valor():
    with api_con_contratos(*ANULADO_Y_LUIS_EN_JULIO) as cliente:
        respuesta = cliente.get(
            "/contratos", params=JUNIO_Y_JULIO | {"anulados": ["true", "false"]}
        )

    assert respuesta.request.url.query.endswith(b"&anulados=true&anulados=false")
    comprobar_listado(respuesta, [LUIS_EN_JULIO])


# --- contratos solapados ---

TEMPORAL_PARA_LUIS = TEMPORAL_ANA | {"id_empleado": 2}


def solape(id_empleado, menor, mayor, primer_dia, ultimo_dia):
    return {
        "id_empleado": id_empleado,
        "id_contrato_menor": menor,
        "id_contrato_mayor": mayor,
        "primer_dia": primer_dia,
        "ultimo_dia": ultimo_dia,
    }


@pytest.mark.parametrize(
    ("contratos", "esperados"),
    [
        pytest.param(
            [TEMPORAL_ANA, INDEFINIDO_LUIS, PRACTICAS_ANA], [SOLAPE_ANA], id="ca262-uno"
        ),
        pytest.param(
            [TEMPORAL_ANA, PRACTICAS_ANA | {"fecha_inicio": "2026-06-30"}],
            [SOLAPE_ANA | {"primer_dia": "2026-06-30", "ultimo_dia": "2026-06-30"}],
            id="ca263-un-solo-dia",
        ),
        pytest.param(
            [TEMPORAL_ANA, PRACTICAS_ANA | {"fecha_inicio": "2026-07-01"}],
            [],
            id="ca264-dias-seguidos",
        ),
        pytest.param(
            [TEMPORAL_PARA_LUIS, INDEFINIDO_LUIS],
            [solape(2, 1, 2, "2026-01-01", "2026-06-30")],
            id="ca265-uno-sin-fecha-fin",
        ),
        pytest.param(
            [
                INDEFINIDO_LUIS,
                TEMPORAL_MARTA | {"id_empleado": 2, "fecha_fin": "2025-08-31"},
            ],
            [],
            id="ca266-termina-antes-del-indefinido",
        ),
        pytest.param(
            [TEMPORAL_ANA, PRACTICAS_ANA | {"id_empleado": 2}],
            [],
            id="ca267-distinto-empleado",
        ),
        pytest.param(
            [PRACTICAS_ANA | {"id_empleado": 3, "fecha_inicio": "2025-06-01"}, TEMPORAL_MARTA],
            [solape(3, 3, 4, "2025-06-01", "2025-12-31")],
            id="ca269-empleado-de-baja",
        ),
        pytest.param([], [], id="ca270-sin-contratos"),
        pytest.param(
            [
                TEMPORAL_PARA_LUIS,
                INDEFINIDO_LUIS,
                PRACTICAS_ANA,
                TEMPORAL_MARTA | {"id_empleado": 1, "fecha_fin": "2026-03-31"},
            ],
            [
                solape(1, 3, 4, "2026-03-01", "2026-03-31"),
                solape(2, 1, 2, "2026-01-01", "2026-06-30"),
            ],
            id="ca273-ordena-por-empleado",
        ),
        pytest.param(
            [TEMPORAL_PARA_LUIS | {"tipo": "indefinido", "fecha_fin": None}, INDEFINIDO_LUIS],
            [solape(2, 1, 2, "2026-01-01", None)],
            id="ca274-los-dos-sin-fecha-fin",
        ),
        pytest.param(
            [PRACTICAS_ANA, INDEFINIDO_ANA, TEMPORAL_ANA],
            [
                solape(1, 1, 2, "2026-01-01", "2026-06-30"),
                solape(1, 1, 3, "2026-03-01", "2026-06-30"),
                solape(1, 2, 3, "2026-03-01", "2026-12-31"),
            ],
            id="ca275-tres-parejas-ordenadas",
        ),
        pytest.param(
            [
                TEMPORAL_ANA | {"fecha_inicio": "2024-01-01", "fecha_fin": "2024-06-30"},
                PRACTICAS_ANA | {"fecha_inicio": "2024-03-01", "fecha_fin": "2024-12-31"},
            ],
            [SOLAPE_ANA | {"primer_dia": "2024-03-01", "ultimo_dia": "2024-06-30"}],
            id="ca276-ya-pasado",
        ),
    ],
)
def test_ca262_263_264_265_266_267_269_270_273_274_275_276_solapados(contratos, esperados):
    with api_con_contratos(*contratos) as cliente:
        respuesta = cliente.get("/contratos/solapados")

    comprobar_listado(respuesta, esperados)


def test_ca268_un_contrato_anulado_no_se_solapa():
    with api_con_contratos(TEMPORAL_ANA, PRACTICAS_ANA) as cliente:
        primera = cliente.get("/contratos/solapados")
        anular_contrato(cliente, PRACTICAS_ANA)
        segunda = cliente.get("/contratos/solapados")

    comprobar_listado(primera, [SOLAPE_ANA])
    comprobar_listado(segunda, [])


def test_ca271_registro_y_correccion_no_avisan_del_solape():
    practicas = PRACTICAS_ANA | {"id_contrato": 2}

    with api_con_contratos(TEMPORAL_ANA) as cliente:
        registro = enviar_contrato(cliente, 1, datos_contrato(PRACTICAS_ANA))
        correccion = enviar_correccion(
            cliente, 2, datos_contrato(PRACTICAS_ANA, salario_anual=19000)
        )

    comprobar_registrado(registro, practicas)
    comprobar_contrato(correccion, practicas | {"salario_anual": 19000})


@pytest.mark.parametrize(
    ("parametro", "valor"),
    [
        pytest.param("tipo", "temporal", id="ca272-tipo"),
        pytest.param("vencidos", "true", id="ca272-vencidos"),
        pytest.param("anulados", "true", id="ca272-anulados"),
    ],
)
def test_ca272_solapados_no_admite_parametros(parametro, valor):
    with api_con_contratos(TEMPORAL_ANA, PRACTICAS_ANA) as cliente:
        respuesta = cliente.get("/contratos/solapados", params={parametro: valor})

    comprobar_422_de_un_parametro(respuesta, parametro)


def test_ca277_solapados_usa_los_datos_de_cada_momento():
    with api_con_contratos(TEMPORAL_ANA, PRACTICAS_ANA) as cliente:
        corregir_contrato(cliente, PRACTICAS_ANA, fecha_inicio="2026-07-01")
        primera = cliente.get("/contratos/solapados")
        corregir_contrato(cliente, PRACTICAS_ANA, fecha_inicio="2026-03-01")
        segunda = cliente.get("/contratos/solapados")

    comprobar_listado(primera, [])
    comprobar_listado(segunda, [SOLAPE_ANA])


# --- arranque ---


def test_ca136_arranque_carga_el_formato_anterior_a_los_contratos():
    escribir_texto(
        """{
          "empleados": [
            {"id": 1, "nombre": "Ana López", "email": "ana@empresa.com",
             "cargo": "desarrollador", "activo": true},
            {"id": 2, "nombre": "Luis Pérez", "email": "luis@empresa.com",
             "cargo": "analista", "activo": true},
            {"id": 3, "nombre": "Marta Ruiz", "email": "marta@empresa.com",
             "cargo": "soporte", "activo": false}
          ],
          "contratos": []
        }"""
    )

    with TestClient(app) as cliente:
        respuesta = cliente.get("/empleados")

    assert respuesta.status_code == 200
    assert respuesta.json() == [ANA, LUIS, MARTA]


def test_ca167_arranque_admite_un_contrato_sin_la_clave_fecha_fin():
    with api_con_contratos(sin_campo(INDEFINIDO_LUIS, "fecha_fin")) as cliente:
        respuesta = cliente.get("/empleados/2/contratos")

    comprobar_listado(respuesta, [INDEFINIDO_LUIS])


def test_ca219_arranque_carga_el_formato_anterior_a_las_anulaciones():
    escribir_texto(
        """{
          "empleados": [
            {"id": 1, "nombre": "Ana López", "email": "ana@empresa.com",
             "cargo": "desarrollador", "activo": true},
            {"id": 2, "nombre": "Luis Pérez", "email": "luis@empresa.com",
             "cargo": "analista", "activo": true},
            {"id": 3, "nombre": "Marta Ruiz", "email": "marta@empresa.com",
             "cargo": "soporte", "activo": false}
          ],
          "contratos": [
            {"id_contrato": 1, "id_empleado": 1, "fecha_inicio": "2026-01-01",
             "fecha_fin": "2026-06-30", "salario_anual": 24000.5, "tipo": "temporal"},
            {"id_contrato": 2, "id_empleado": 2, "fecha_inicio": "2025-09-01",
             "fecha_fin": null, "salario_anual": 30000, "tipo": "indefinido"}
          ]
        }"""
    )
    contenido_antes = storage.RUTA_DB.read_bytes()

    with TestClient(app) as cliente:
        sin_filtro = cliente.get("/empleados/1/contratos")
        anulados = cliente.get("/empleados/1/contratos", params={"anulados": "true"})

    comprobar_listado(sin_filtro, [TEMPORAL_ANA])
    comprobar_listado(anulados, [])
    assert storage.RUTA_DB.read_bytes() == contenido_antes


def test_ca222_marca_false_del_fichero_no_se_ve():
    escribir_datos([ANA], [TEMPORAL_ANA | {"anulado": False}])

    with TestClient(app) as cliente:
        respuesta = cliente.get("/empleados/1/contratos")

    comprobar_listado(respuesta, [TEMPORAL_ANA])


def test_ca223_marca_false_del_fichero_no_se_vuelve_a_guardar():
    escribir_datos([ANA], [TEMPORAL_ANA | {"anulado": False}])

    with TestClient(app) as cliente:
        registrar_contrato(cliente, INDEFINIDO_ANA)

    assert leer_fichero()["contratos"] == [TEMPORAL_ANA, INDEFINIDO_ANA]


# --- fichero dañado ---

EMPLEADO_INEXISTENTE = ([ANA], [TEMPORAL_ANA | {"id_empleado": 4}])
ID_CONTRATO_REPETIDO = ([ANA, LUIS], [TEMPORAL_ANA, INDEFINIDO_LUIS | {"id_contrato": 1}])
SALARIO_CERO = ([ANA], [TEMPORAL_ANA | {"salario_anual": 0}])


@pytest.mark.parametrize(
    ("empleados", "contratos"),
    [
        pytest.param(*EMPLEADO_INEXISTENTE, id="ca137-empleado-inexistente"),
        pytest.param(*ID_CONTRATO_REPETIDO, id="ca138-id-contrato-repetido"),
        pytest.param([ANA], [sin_campo(TEMPORAL_ANA, "tipo")], id="ca139-sin-tipo"),
        pytest.param(
            [ANA],
            [TEMPORAL_ANA | {"fecha_inicio": "2026-01-01T00:00:00"}],
            id="ca139-fecha-inicio-con-hora",
        ),
        pytest.param(
            [ANA], [TEMPORAL_ANA | {"fecha_fin": None}], id="ca139-temporal-sin-fin"
        ),
        pytest.param(
            [ANA],
            [TEMPORAL_ANA | {"fecha_fin": "2025-12-31"}],
            id="ca139-fin-anterior-al-inicio",
        ),
        pytest.param(*SALARIO_CERO, id="ca139-salario-0"),
        *(
            pytest.param(
                [ANA],
                [alta_con_literal(TEMPORAL_ANA, "salario_anual", literal)],
                id=f"ca139-salario-{literal}",
            )
            for literal in ("Infinity", "1e999")
        ),
    ],
)
def test_ca137_138_139_cargar_contratos_que_incumplen_el_formato(empleados, contratos):
    escribir_datos(empleados, contratos)

    comprobar_fichero_danado(storage.cargar)


@pytest.mark.parametrize(
    ("empleados", "contratos"),
    [
        pytest.param(*EMPLEADO_INEXISTENTE, id="empleado-inexistente"),
        pytest.param(*ID_CONTRATO_REPETIDO, id="id-contrato-repetido"),
        pytest.param(*SALARIO_CERO, id="salario-0"),
    ],
)
def test_ca166_contrato_no_valido_impide_arrancar_y_no_modifica_el_fichero(
    empleados, contratos
):
    escribir_datos(empleados, contratos)
    contenido_antes = storage.RUTA_DB.read_bytes()

    comprobar_fichero_danado(arrancar_y_parar)

    assert storage.RUTA_DB.read_bytes() == contenido_antes


MARCAS_NO_VALIDAS = [
    pytest.param("quizás", id="texto"),
    pytest.param("true", id="true-como-texto"),
    pytest.param(1, id="1"),
    pytest.param(None, id="null"),
]


@pytest.mark.parametrize("marca", MARCAS_NO_VALIDAS)
def test_ca220_cargar_una_marca_no_valida(marca):
    escribir_datos([ANA], [TEMPORAL_ANA | {"anulado": marca}])

    comprobar_fichero_danado(storage.cargar)


@pytest.mark.parametrize("marca", MARCAS_NO_VALIDAS)
def test_ca221_marca_no_valida_impide_arrancar_y_no_modifica_el_fichero(marca):
    escribir_datos([ANA], [TEMPORAL_ANA | {"anulado": marca}])
    contenido_antes = storage.RUTA_DB.read_bytes()

    comprobar_fichero_danado(arrancar_y_parar)

    assert storage.RUTA_DB.read_bytes() == contenido_antes


@pytest.mark.parametrize(
    "cambio",
    [
        pytest.param({"salario_anual": 0}, id="ca224-salario-0"),
        pytest.param({"id_empleado": 4}, id="ca224-empleado-inexistente"),
    ],
)
def test_ca224_cargar_un_anulado_que_incumple_el_formato(cambio):
    escribir_datos([ANA], [anulado(TEMPORAL_ANA) | cambio])

    comprobar_fichero_danado(storage.cargar)
