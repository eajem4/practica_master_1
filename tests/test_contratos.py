from datetime import date

import pytest
from fastapi.testclient import TestClient

from app import storage
from app.main import app
from tests.utilidades import (
    ALTA_EVA,
    ANA,
    EMPLEADO_DE_BAJA,
    INDEFINIDO_LUIS,
    LUIS,
    MARTA,
    NO_CODIFICABLE,
    NO_ENCONTRADO,
    PRACTICAS_ANA,
    TEMPORAL_ANA,
    TEMPORAL_MARTA,
    alta_con_literal,
    api_con_contratos,
    comprobar_422,
    comprobar_422_de_un_campo,
    comprobar_422_de_un_parametro,
    comprobar_422_reducido,
    comprobar_fichero_danado,
    comprobar_listado,
    comprobar_registrado,
    dar_de_alta,
    datos_actualizacion,
    datos_contrato,
    enviar_actualizacion,
    enviar_contrato,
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
