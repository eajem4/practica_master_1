"""API en otro proceso, que el sistema termina si escribe más allá de un byte.

La usa `interrumpir_api`, de `tests/utilidades.py`:
`python -B -m tests.api_interrumpida <ruta del fichero> <arrancar|corregir> <byte>`.
"""

import resource
import signal
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from app import storage
from app.main import app
from tests.utilidades import TEMPORAL_ANA, datos_contrato, enviar_correccion


def limitar(byte):
    """Desde ahora, escribir más allá de ese byte de cualquier fichero mata el proceso.

    Python ignora la señal `SIGXFSZ`: hay que devolverle su acción por defecto.
    """
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    signal.signal(signal.SIGXFSZ, signal.SIG_DFL)
    resource.setrlimit(resource.RLIMIT_FSIZE, (byte, byte))


def arrancar(byte):
    """Se interrumpe mientras arranca (CA-288)."""
    limitar(byte)
    with TestClient(app):
        pass


def corregir(byte):
    """Se interrumpe mientras corrige el temporal de Ana (CA-289)."""
    datos = datos_contrato(TEMPORAL_ANA, salario_anual=26000)
    with TestClient(app) as cliente:
        limitar(byte)
        assert enviar_correccion(cliente, 1, datos).status_code == 200


if __name__ == "__main__":
    storage.RUTA_DB = Path(sys.argv[1])
    {"arrancar": arrancar, "corregir": corregir}[sys.argv[2]](int(sys.argv[3]))
