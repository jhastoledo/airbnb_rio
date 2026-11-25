"""Métricas de avaliação (classificação binária)."""

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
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
