"""Métricas de avaliação (classificação binária e regressão)."""

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    f1_score,
    mean_absolute_error,
    precision_score,
    r2_score,
    recall_score,
    roc_auc_score,
    root_mean_squared_error,
    root_mean_squared_log_error,
)


def metricas_classificacao(y_true, y_pred, y_proba=None) -> dict:
    """Métricas principais de classificação binária.

    `y_proba` (probabilidade da classe positiva) habilita ROC AUC e PR AUC.
    """
    resultado = {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
    }
    if y_proba is not None:
        resultado["roc_auc"] = roc_auc_score(y_true, y_proba)
        resultado["average_precision"] = average_precision_score(y_true, y_proba)
    return resultado


def comparar_modelos(resultados: dict[str, dict], ordenar_por: str | None = None):
    """Tabela comparativa a partir de {nome_do_modelo: dict_de_metricas}."""
    tabela = pd.DataFrame(resultados).T
    if ordenar_por is None:
        ordenar_por = "roc_auc" if "roc_auc" in tabela.columns else tabela.columns[0]
    return tabela.sort_values(ordenar_por, ascending=False)


def metricas_regressao(y_true, y_pred) -> dict:
    """Métricas de regressão para o preço.

    RMSLE (erro relativo, a métrica principal), RMSE e MAE em reais, MdAPE
    (erro percentual mediano: metade dos anúncios erra menos que isso) e R².
    """
    y_true = np.asarray(y_true, dtype="float64")
    y_pred = np.asarray(y_pred, dtype="float64")
    return {
        "RMSLE": root_mean_squared_log_error(y_true, y_pred),
        "RMSE": root_mean_squared_error(y_true, y_pred),
        "MAE": mean_absolute_error(y_true, y_pred),
        "MdAPE": float(np.median(np.abs(y_pred - y_true) / y_true)),
        "R2": r2_score(y_true, y_pred),
    }
