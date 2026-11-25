"""Utilidades gerais: logger e verificação do ambiente Python."""

import logging
import os
import sys
from pathlib import Path

from src.config import ROOT


def get_logger(nome: str = "projeto", nivel: int = logging.INFO) -> logging.Logger:
    """Logger com horário e nível, sem duplicar handlers ao rodar a célula de novo."""
    logger = logging.getLogger(nome)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", "%H:%M:%S")
        )
        logger.addHandler(handler)
    logger.setLevel(nivel)
    return logger


def verificar_ambiente(executavel: str | None = None) -> Path:
    """Confirma que o Python em uso é o .venv DESTE projeto.

    Para o notebook na primeira célula se o kernel for de outro ambiente
    (Anaconda base, outro projeto...). Devolve o caminho do executável.
    """
    # abspath normaliza caminhos relativos (..\.venv) sem seguir links simbólicos
    caminho = Path(os.path.abspath(executavel or sys.executable))
    venv = ROOT / ".venv"
    if not caminho.is_relative_to(venv):
        raise RuntimeError(
            "Kernel/interpretador fora do ambiente deste projeto.\n"
            f"  Em uso:   {caminho}\n"
            f"  Esperado: {venv}\n"
            "Selecione o .venv do projeto em Select Kernel -> Python Environments."
        )
    return caminho
