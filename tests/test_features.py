import numpy as np
import pandas as pd

from src.features import (
    converter_booleano,
    converter_preco,
    criar_preprocessamento,
    extrair_banheiros,
    tempo_como_anfitriao,
)


def test_criar_preprocessamento_trata_nulos_e_categorias():
    X = pd.DataFrame(
        {
            "idade": [30, None, 45, 28],
            "hora_extra": ["Sim", "Nao", None, "Sim"],
        }
    )
    prep = criar_preprocessamento(["idade"], ["hora_extra"])
    saida = prep.fit_transform(X)
    # 1 numérica + 2 categorias (Nao, Sim) depois do one-hot
    assert saida.shape == (4, 3)
    assert not pd.isna(saida).any()


def test_criar_preprocessamento_ignora_categoria_nova():
    treino = pd.DataFrame({"idade": [30, 40], "hora_extra": ["Sim", "Nao"]})
    novo = pd.DataFrame({"idade": [35], "hora_extra": ["Talvez"]})
    prep = criar_preprocessamento(["idade"], ["hora_extra"]).fit(treino)
    assert prep.transform(novo).shape == (1, 3)


def test_converter_preco_com_virgula_de_milhar():
    assert converter_preco(pd.Series(["$1,173.25"])).iloc[0] == 1173.25


def test_converter_preco_sem_milhar_devolve_float():
    resultado = converter_preco(pd.Series(["$450.00", "$19.97"]))
    assert resultado.tolist() == [450.0, 19.97]
    assert resultado.dtype == "float64"


def test_converter_preco_mantem_nulos():
    resultado = converter_preco(pd.Series(["$100.00", None, np.nan]))
    assert resultado.isna().tolist() == [False, True, True]


def test_converter_preco_aceita_coluna_ja_numerica():
    resultado = converter_preco(pd.Series([10, 20]))
    assert resultado.tolist() == [10.0, 20.0]
    assert resultado.dtype == "float64"


def test_converter_booleano_mantem_nulo():
    resultado = converter_booleano(pd.Series(["t", "f", None]))
    assert resultado.dtype == "boolean"
    assert resultado.iloc[0] and not resultado.iloc[1]
    assert pd.isna(resultado.iloc[2])


def test_extrair_banheiros_numero_e_compartilhado():
    entrada = pd.Series(
        ["1 bath", "1.5 baths", "2 shared baths", "Half-bath", "Shared half-bath", None]
    )
    resultado = extrair_banheiros(entrada)
    assert resultado["banheiros"].tolist()[:5] == [1.0, 1.5, 2.0, 0.5, 0.5]
    assert np.isnan(resultado["banheiros"].iloc[5])
    assert resultado["banheiro_compartilhado"].tolist()[:5] == [
        False,
        False,
        True,
        False,
        True,
    ]
    assert pd.isna(resultado["banheiro_compartilhado"].iloc[5])


def test_extrair_banheiros_mantem_indice():
    entrada = pd.Series(["1 bath", "2 baths"], index=[10, 20])
    assert extrair_banheiros(entrada).index.tolist() == [10, 20]


def test_tempo_como_anfitriao_soma_meses():
    resultado = tempo_como_anfitriao(pd.Series([2, 0]), pd.Series([6, 3]))
    assert resultado.tolist() == [2.5, 0.25]
