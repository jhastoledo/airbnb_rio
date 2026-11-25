"""Salvar e carregar modelos treinados em models/."""

from pathlib import Path

import joblib

from src.config import CAMINHOS


def salvar_modelo(modelo, nome: str, pasta: str | Path | None = None) -> Path:
    """Salva com joblib (ex.: nome="pipeline_final.joblib")."""
    pasta = Path(pasta) if pasta else CAMINHOS.modelos
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / nome
    joblib.dump(modelo, caminho)
    return caminho


def carregar_modelo(nome: str, pasta: str | Path | None = None):
    """Carrega um modelo salvo com joblib."""
    pasta = Path(pasta) if pasta else CAMINHOS.modelos
    return joblib.load(pasta / nome)
