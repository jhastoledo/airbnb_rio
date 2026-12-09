"""Salvar e carregar modelos treinados em models/."""

from pathlib import Path

import joblib
import numpy as np
from sklearn.compose import TransformedTargetRegressor
from sklearn.pipeline import Pipeline

from src.config import CAMINHOS
from src.features import criar_preprocessamento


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


def montar_modelo(
    regressor, colunas: dict[str, list[str]], min_frequencia: int | None = None
) -> TransformedTargetRegressor:
    """Pré-processamento + regressor, treinando no log do preço e prevendo em reais.

    'colunas' tem as listas "numericas", "categoricas" e "binárias"
    (o coluna_modelo.json do NB02)
    """
    preprocessamento = criar_preprocessamento(
        colunas["numericas"],
        colunas["categoricas"],
        colunas["binarias"],
        min_frequencia=min_frequencia,
    )
    pipeline = Pipeline([("prep", preprocessamento), ("modelo", regressor)])
    return TransformedTargetRegressor(
        regressor=pipeline, func=np.log1p, inverse_func=np.expm1
    )
