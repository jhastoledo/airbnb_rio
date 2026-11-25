import pandas as pd

from src.features import criar_preprocessamento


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
