"""
Ponto de entrada do ArquiTime.

Modos:
    python main.py             # abre a interface gráfica (padrão)
    python main.py --monitor   # modo headless: monitora até Ctrl+C (sem UI)
    python main.py --headless  # só executa o bootstrap e encerra
    python main.py --debug     # logs em nível DEBUG (combina com os demais)
"""

from __future__ import annotations

import atexit
import logging
import signal
import sys
import time

from app import __app_name__, __version__
from app.core import constants
from app.core.bootstrap import bootstrap
from app.core.events import ApplicationStopping, EventBus
from app.utils.logging_config import get_logger
from app.utils.single_instance import SingleInstanceLock


def _run_monitor(container) -> int:  # type: ignore[no-untyped-def]
    """Modo headless: inicia monitoramento e sincronização até Ctrl+C."""
    from app.services.sync.sync_service import SyncService
    from app.services.tracking.service import TrackingService

    logger = get_logger(__name__)
    tracking = container.resolve(TrackingService)

    if not tracking.start():
        print(
            "Monitoramento bloqueado: falta consentimento (LGPD).\n"
            'Defina "consent_given": true no settings.json ou use a interface.',
            file=sys.stderr,
        )
        return 2

    sync = container.resolve(SyncService)
    sync.start()

    stop = {"flag": False}

    def _handle(_signum, _frame):  # type: ignore[no-untyped-def]
        stop["flag"] = True

    signal.signal(signal.SIGINT, _handle)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _handle)

    logger.info("Monitorando (headless)... Ctrl+C para encerrar.")
    try:
        while not stop["flag"]:
            time.sleep(0.5)
    finally:
        tracking.stop()
        sync.stop()
    return 0


def _run_gui(container) -> int:  # type: ignore[no-untyped-def]
    """Abre a interface gráfica."""
    try:
        from app.ui.app import run_app
    except ImportError:
        get_logger(__name__).exception("PySide6 não disponível.")
        print(
            "Interface indisponível: instale as dependências "
            "(pip install -r requirements.txt).",
            file=sys.stderr,
        )
        return 3
    return run_app(container)


def main(argv: list[str] | None = None) -> int:
    """Executa a aplicação e retorna o código de saída do processo."""
    argv = argv if argv is not None else sys.argv[1:]
    debug = "--debug" in argv
    log_level = logging.DEBUG if debug else logging.INFO

    # Garante que só uma instância do ArquiTime rode por vez: um app de
    # bandeja rodando em dobro duplicaria monitoramento, bandeja e poderia
    # gerar condições de corrida na fila de sincronização (mesmo SQLite).
    constants.ensure_directories()
    lock = SingleInstanceLock(constants.APP_HOME)
    if not lock.acquire():
        print(
            "O ArquiTime já está em execução (veja o ícone na bandeja "
            "do sistema).",
            file=sys.stderr,
        )
        return 4
    atexit.register(lock.release)

    try:
        container = bootstrap(log_level=log_level)
    except Exception:  # noqa: BLE001
        logging.getLogger(__name__).exception("Falha no bootstrap da aplicação.")
        print("Erro fatal ao iniciar o ArquiTime. Verifique os logs.",
              file=sys.stderr)
        return 1

    logger = get_logger(__name__)
    logger.info("%s v%s pronto.", __app_name__, __version__)

    if "--monitor" in argv:
        return _run_monitor(container)

    if "--headless" in argv:
        event_bus = container.resolve(EventBus)
        event_bus.publish(ApplicationStopping(reason="headless"))
        logger.info("Encerrando (modo headless).")
        return 0

    return _run_gui(container)


if __name__ == "__main__":
    raise SystemExit(main())
