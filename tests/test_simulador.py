import numpy as np
import pandas as pd
import pytest
from lightgbm import LGBMRegressor

from src.models import montar_modelo
from src.simulador import (
    anuncio_de_referencia,
    contribuicoes,
    imovel_mais_comum,
    montar_anuncio,
    referencias_por_bairro,
)

COLUNAS = {
    "numericas": ["latitude", "longitude", "dist_orla_km", "bedrooms"],
    "categoricas": ["neighbourhood_cleansed", "room_type", "property_type"],
    "binarias": ["amen_pool"],
}


@pytest.fixture
def treino():
    rng = np.random.default_rng(0)
    n = 60
    bairro = rng.choice(["Leblon", "Centro"], n)
    tipo = rng.choice(["Entire home/apt", "Private room"], n)
    X = pd.DataFrame(
        {
            "latitude": np.where(bairro == "Leblon", -22.98, -22.90)
            + rng.normal(0, 0.003, n),
            "longitude": np.where(bairro == "Leblon", -43.22, -43.18)
            + rng.normal(0, 0.003, n),
            "dist_orla_km": np.where(bairro == "Leblon", 0.4, 3.0) + rng.random(n),
            "bedrooms": rng.integers(1, 4, n).astype(float),
            "neighbourhood_cleansed": bairro,
            "room_type": tipo,
            "property_type": np.where(
                tipo == "Entire home/apt",
                "Entire rental unit",
                "Private room in rental unit",
            ),
            "amen_pool": rng.random(n) < 0.3,
        }
    )
    y = 200 * X["bedrooms"] * np.where(bairro == "Leblon", 2.0, 1.0)
    return X, y


def test_referencia_usa_mediana_e_moda(treino):
    X, _ = treino
    ref = anuncio_de_referencia(X, COLUNAS)
    assert ref["bedrooms"] == X["bedrooms"].median()
    assert ref["room_type"] == X["room_type"].mode().iloc[0]
    assert set(ref.index) == set(sum(COLUNAS.values(), []))


def test_montar_anuncio_aplica_bairro_tipo_e_entradas(treino):
    X, _ = treino
    ref = anuncio_de_referencia(X, COLUNAS)
    bairros = referencias_por_bairro(X)
    anuncio = montar_anuncio(
        {
            "neighbourhood_cleansed": "Centro",
            "room_type": "Private room",
            "bedrooms": 3,
        },
        ref,
        bairros,
        imovel_mais_comum(X),
    )
    assert anuncio.shape == (1, len(ref))
    assert anuncio.loc[0, "latitude"] == bairros.loc["Centro", "latitude"]
    assert anuncio.loc[0, "property_type"] == "Private room in rental unit"
    assert anuncio.loc[0, "bedrooms"] == 3


def test_montar_anuncio_recusa_bairro_e_coluna_desconhecidos(treino):
    X, _ = treino
    args = (anuncio_de_referencia(X, COLUNAS), referencias_por_bairro(X), {})
    with pytest.raises(ValueError):
        montar_anuncio({"neighbourhood_cleansed": "Atlântida"}, *args)
    with pytest.raises(KeyError):
        montar_anuncio({"coluna_inventada": 1}, *args)


def test_contribuicoes_reconstroem_a_previsao(treino):
    X, y = treino
    modelo = montar_modelo(
        LGBMRegressor(n_estimators=20, min_child_samples=5, verbose=-1), COLUNAS
    ).fit(X, y)
    anuncio = X.iloc[[0]]

    base, efeitos = contribuicoes(modelo, anuncio, COLUNAS)

    reconstruida = np.expm1(np.log1p(base) + np.log1p(efeitos).sum())
    assert reconstruida == pytest.approx(modelo.predict(anuncio)[0], rel=1e-6)
    assert set(efeitos.index) == set(sum(COLUNAS.values(), []))
