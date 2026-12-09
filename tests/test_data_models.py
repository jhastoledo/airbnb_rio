import numpy as np
import pandas as pd
import pytest
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LogisticRegression

from src.data import carregar_processado, ler_arquivo, salvar_processado
from src.features import dividir_treino_teste
from src.models import carregar_modelo, montar_modelo, salvar_modelo


@pytest.fixture
def df_exemplo():
    return pd.DataFrame(
        {
            "x1": range(20),
            "x2": [v * 0.5 for v in range(20)],
            "alvo": [0, 1] * 10,
        }
    )


@pytest.mark.parametrize("nome", ["dados.parquet", "dados.csv"])
def test_salvar_e_carregar_processado(tmp_path, df_exemplo, nome):
    caminho = salvar_processado(df_exemplo, nome, pasta=tmp_path)
    assert caminho.exists()
    lido = carregar_processado(nome, pasta=tmp_path)
    pd.testing.assert_frame_equal(lido, df_exemplo)


def test_formato_nao_suportado(tmp_path):
    with pytest.raises(ValueError, match="não suportado"):
        ler_arquivo(tmp_path / "arquivo.txt")


def test_dividir_treino_teste_estratificado(df_exemplo):
    X_tr, X_te, y_tr, y_te = dividir_treino_teste(
        df_exemplo, alvo="alvo", test_size=0.2, estratificar=True
    )
    assert len(X_te) == 4
    assert "alvo" not in X_tr.columns
    assert y_te.value_counts().to_dict() == {0: 2, 1: 2}


def test_dividir_sem_alvo_da_erro(df_exemplo, monkeypatch):
    from src.config import CONFIG

    monkeypatch.setitem(CONFIG["dados"], "target_col", None)
    with pytest.raises(ValueError, match="target_col"):
        dividir_treino_teste(df_exemplo)


def test_salvar_e_carregar_modelo(tmp_path, df_exemplo):
    modelo = LogisticRegression().fit(df_exemplo[["x1", "x2"]], df_exemplo["alvo"])
    salvar_modelo(modelo, "modelo.joblib", pasta=tmp_path)
    carregado = carregar_modelo("modelo.joblib", pasta=tmp_path)
    assert (
        carregado.predict(df_exemplo[["x1", "x2"]])
        == modelo.predict(df_exemplo[["x1", "x2"]])
    ).all()


def test_dividir_treino_teste_agrupado_nao_mistura_grupos():
    df = pd.DataFrame(
        {"anfitriao": [i // 4 for i in range(40)], "x": range(40), "alvo": range(40)}
    )
    X_tr, X_te, y_tr, y_te = dividir_treino_teste(
        df, alvo="alvo", test_size=0.2, grupo="anfitriao"
    )
    assert set(X_tr["anfitriao"]).isdisjoint(X_te["anfitriao"])
    assert len(X_tr) + len(X_te) == 40
    assert len(X_te) == 8


def test_montar_modelo_treina_no_log_e_preve_em_reais():
    X = pd.DataFrame(
        {
            "area": [50.0, 60.0, 70.0, 80.0],
            "bairro": ["A", "A", "B", "B"],
            "flag": pd.array([True, False, True, None], dtype="boolean"),
        }
    )
    y = pd.Series([100.0, 200.0, 400.0, 800.0])
    colunas = {"numericas": ["area"], "categoricas": ["bairro"], "binarias": ["flag"]}
    modelo = montar_modelo(DummyRegressor(strategy="mean"), colunas).fit(X, y)
    # a média é calculada no log e a previsão volta para reais
    esperado = np.expm1(np.log1p(y).mean())
    assert np.allclose(modelo.predict(X), esperado)
