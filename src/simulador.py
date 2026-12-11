"""Montagem de um anúncio a partir do formulário do app e explicação da previsão.

O formulário do simulador pede só as variáveis que mais pesam no preço. As
outras colunas do modelo vêm de um **anúncio de referência**: a mediana das
numéricas e o valor mais comum das demais, calculados no treino. A posição
(latitude e longitude) vem da mediana dos anúncios do bairro escolhido.
"""

import numpy as np
import pandas as pd

TIPOS_DE_QUARTO = {
    "Imóvel inteiro": "Entire home/apt",
    "Quarto privado": "Private room",
    "Quarto compartilhado": "Shared room",
}


def anuncio_de_referencia(X: pd.DataFrame, colunas: dict) -> pd.Series:
    """Mediana das numéricas e valor mais comum das categóricas e binárias."""
    valores = {c: X[c].median() for c in colunas["numericas"]}
    for c in colunas["categoricas"] + colunas["binarias"]:
        valores[c] = X[c].mode().iloc[0]
    return pd.Series(valores)


def referencias_por_bairro(X: pd.DataFrame) -> pd.DataFrame:
    """Coordenadas e distância da orla medianas de cada bairro, com a contagem."""
    return (
        X.groupby("neighbourhood_cleansed")
        .agg(
            latitude=("latitude", "median"),
            longitude=("longitude", "median"),
            dist_orla_km=("dist_orla_km", "median"),
            anuncios=("latitude", "size"),
        )
        .sort_index()
    )


def imovel_mais_comum(X: pd.DataFrame) -> dict[str, str]:
    """O property_type mais frequente de cada room_type."""
    return (
        X.groupby("room_type")["property_type"]
        .agg(lambda s: s.mode().iloc[0])
        .to_dict()
    )


def montar_anuncio(
    entradas: dict,
    referencia: pd.Series,
    bairros: pd.DataFrame,
    imoveis: dict[str, str],
) -> pd.DataFrame:
    """Uma linha com todas as colunas do modelo, a partir das respostas do formulário.

    entradas: as colunas do modelo que o formulário preencheu (por exemplo
    {"neighbourhood_cleansed": "Ipanema", "bedrooms": 2, "amen_pool": True}).
    """
    anuncio = referencia.copy()
    bairro = entradas.get("neighbourhood_cleansed", anuncio["neighbourhood_cleansed"])
    if bairro not in bairros.index:
        raise ValueError(f"Bairro desconhecido: {bairro}")
    anuncio["latitude"] = bairros.loc[bairro, "latitude"]
    anuncio["longitude"] = bairros.loc[bairro, "longitude"]
    anuncio["dist_orla_km"] = bairros.loc[bairro, "dist_orla_km"]

    tipo = entradas.get("room_type", anuncio["room_type"])
    anuncio["property_type"] = imoveis.get(tipo, anuncio["property_type"])

    for coluna, valor in entradas.items():
        if coluna not in anuncio.index:
            raise KeyError(f"Coluna fora do modelo: {coluna}")
        anuncio[coluna] = valor
    return anuncio.to_frame().T.infer_objects()


def contribuicoes(
    modelo, anuncio: pd.DataFrame, colunas: dict
) -> tuple[float, pd.Series]:
    """Valor base e contribuição de cada variável original, em % do preço.

    Usa o SHAP nativo do LightGBM (pred_contrib=True), sem a biblioteca shap.
    As colunas do one-hot são somadas de volta na variável original e, como o
    modelo trabalha no log do preço, cada contribuição vira expm1(soma), ou
    seja, o quanto a variável sozinha multiplica a previsão.
    """
    pipeline = modelo.regressor_
    prep = pipeline.named_steps["prep"]
    lightgbm = pipeline.named_steps["modelo"]

    nomes_cat = (
        prep.named_transformers_["cat"]
        .named_steps["ohe"]
        .get_feature_names_out(colunas["categoricas"])
    )
    nomes = colunas["numericas"] + list(nomes_cat) + colunas["binarias"]
    valores = lightgbm.predict(prep.transform(anuncio), pred_contrib=True)[0]

    origem = [
        next((c for c in colunas["categoricas"] if nome.startswith(f"{c}_")), nome)
        for nome in nomes
    ]
    por_variavel = pd.Series(valores[:-1], index=origem).groupby(level=0).sum()
    base = float(np.expm1(valores[-1]))
    efeito = np.expm1(por_variavel)
    return base, efeito.reindex(efeito.abs().sort_values(ascending=False).index)
