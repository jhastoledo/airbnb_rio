"""
utils.py — Carregamento dos artefatos do app, com cache.

Padrões deploy-safe:
  • Caminhos relativos a este arquivo (funcionam no Streamlit Cloud)
  • @st.cache_resource para os modelos (objetos pesados, uma instância)
  • @st.cache_data para tabelas e números (copiados a cada uso)
"""

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src.features import variaveis_cluster
from src.models import carregar_modelo
from src.simulador import (
    anuncio_de_referencia,
    imovel_mais_comum,
    referencias_por_bairro,
)

ROOT = Path(__file__).resolve().parent.parent
DADOS = ROOT / "data" / "processed"


@st.cache_resource
def carregar_modelos():
    """Pipeline de preço e artefato dos perfis (KMeans + renumeração + nomes)."""
    return carregar_modelo("pipeline_final.joblib"), carregar_modelo(
        "clusterizacao.joblib"
    )


@st.cache_data
def carregar_json(caminho: Path) -> dict:
    return json.loads(caminho.read_text(encoding="utf-8"))


@st.cache_data
def carregar_referencias():
    """Colunas do modelo, anúncio de referência, bairros e imóvel mais comum por tipo."""
    colunas = carregar_json(DADOS / "colunas_modelo.json")
    X = pd.read_parquet(DADOS / "X_treino.parquet").set_index("id")
    return (
        colunas,
        anuncio_de_referencia(X, colunas),
        referencias_por_bairro(X),
        imovel_mais_comum(X),
    )


@st.cache_data
def faixa_tipica() -> tuple[float, float]:
    """Quartis da razão real / previsto no teste: metade dos anúncios cai entre eles."""
    modelo, _ = carregar_modelos()
    X = pd.read_parquet(DADOS / "X_teste.parquet").set_index("id")
    y = pd.read_parquet(DADOS / "y_teste.parquet").set_index("id")["preco"]
    razao = y / modelo.predict(X)
    return float(razao.quantile(0.25)), float(razao.quantile(0.75))


@st.cache_data
def preco_por_perfil() -> pd.Series:
    """Diária mediana do treino em cada perfil, pelo nome do perfil."""
    _, perfis = carregar_modelos()
    X = pd.read_parquet(DADOS / "X_treino.parquet").set_index("id")
    y = pd.read_parquet(DADOS / "y_treino.parquet").set_index("id")["preco"]
    rotulos = perfis["pipeline"].predict(variaveis_cluster(X))
    nomes = (
        pd.Series(rotulos, index=X.index).map(perfis["renumerar"]).map(perfis["nomes"])
    )
    return y.groupby(nomes).median()


def perfil_do_anuncio(anuncio: pd.DataFrame) -> tuple[int, str]:
    """Número e nome do perfil de um anúncio."""
    _, perfis = carregar_modelos()
    rotulo = int(perfis["pipeline"].predict(variaveis_cluster(anuncio))[0])
    numero = perfis["renumerar"][rotulo]
    return numero, perfis["nomes"][numero]


def reais(valor: float) -> str:
    """6200 -> 'R$ 6.200'."""
    return f"R$ {valor:,.0f}".replace(",", ".")
