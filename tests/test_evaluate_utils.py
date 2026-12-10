import numpy as np
import pytest

from src.config import ROOT
from src.evaluate import comparar_modelos, metricas_classificacao, metricas_regressao
from src.utils import verificar_ambiente


def test_metricas_basicas():
    m = metricas_classificacao([0, 1, 1, 0], [0, 1, 0, 0])
    assert m["accuracy"] == pytest.approx(0.75)
    assert m["precision"] == pytest.approx(1.0)
    assert m["recall"] == pytest.approx(0.5)
    assert "roc_auc" not in m


def test_metricas_com_probabilidade():
    m = metricas_classificacao([0, 1, 1, 0], [0, 1, 1, 0], y_proba=[0.1, 0.9, 0.8, 0.2])
    assert m["roc_auc"] == pytest.approx(1.0)
    assert m["average_precision"] == pytest.approx(1.0)


def test_comparar_modelos_ordena_por_roc_auc():
    tabela = comparar_modelos(
        {"baseline": {"roc_auc": 0.5}, "rf": {"roc_auc": 0.9}, "lr": {"roc_auc": 0.8}}
    )
    assert list(tabela.index) == ["rf", "lr", "baseline"]


def test_verificar_ambiente_aceita_venv_do_projeto():
    exe = ROOT / ".venv" / "Scripts" / "python.exe"
    assert verificar_ambiente(str(exe)) == exe


def test_verificar_ambiente_recusa_outro_python(tmp_path):
    with pytest.raises(RuntimeError, match="fora do ambiente"):
        verificar_ambiente(str(tmp_path / "anaconda3" / "python.exe"))


def test_verificar_ambiente_aceita_caminho_relativo(monkeypatch):
    monkeypatch.chdir(ROOT / "notebooks")
    relativo = str(ROOT.joinpath(".venv", "Scripts", "python.exe").relative_to(ROOT))
    assert verificar_ambiente("../" + relativo).name == "python.exe"


def test_metricas_regressao_valores_conhecidos():
    y_true = [100.0, 200.0]
    y_pred = [110.0, 180.0]
    m = metricas_regressao(y_true, y_pred)
    assert m["MAE"] == pytest.approx(15.0)
    assert m["RMSE"] == pytest.approx(np.sqrt((10**2 + 20**2) / 2))
    assert m["MdAPE"] == pytest.approx(0.10)
    erros_log = np.log1p(y_pred) - np.log1p(y_true)
    assert m["RMSLE"] == pytest.approx(np.sqrt(np.mean(erros_log**2)))


def test_metricas_regressao_previsao_perfeita():
    m = metricas_regressao([100.0, 300.0], [100.0, 300.0])
    assert m["RMSLE"] == pytest.approx(0.0)
    assert m["R2"] == pytest.approx(1.0)
