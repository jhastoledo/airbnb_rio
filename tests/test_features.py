import numpy as np
import pandas as pd

from src.features import converter_preco, criar_preprocessamento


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
