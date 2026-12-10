import geopandas as gpd
import joblib
import numpy as np
import pandas as pd
import pytest
from shapely.geometry import box

from src.features import (
    amenidades_frequentes,
    colunas_de_amenidades,
    converter_booleano,
    converter_preco,
    criar_preprocessamento,
    distancia_ate_orla_km,
    extrair_banheiros,
    parsear_amenidades,
    pontos_da_orla,
    sinais_do_texto,
    tempo_como_anfitriao,
    variaveis_cluster,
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


def test_distancia_ate_orla_km():
    orla = np.array([[-22.97, -43.18]])
    lat = pd.Series([-22.97, -22.96], index=["na_praia", "um_km"])
    lon = pd.Series([-43.18, -43.18], index=["na_praia", "um_km"])
    resultado = distancia_ate_orla_km(lat, lon, orla)
    assert resultado["na_praia"] == pytest.approx(0, abs=1e-9)
    assert resultado["um_km"] == pytest.approx(1.112, abs=0.01)
    assert resultado.index.tolist() == ["na_praia", "um_km"]


def test_pontos_da_orla_so_no_bairro_de_praia():
    bairros = gpd.GeoDataFrame(
        {"neighbourhood": ["Praia", "Interior"]},
        geometry=[box(0, 0, 1, 1), box(1, 0, 2, 1)],
        crs="EPSG:4326",
    )
    pontos = pontos_da_orla(bairros, ["Praia"])
    assert pontos.shape[1] == 2 and len(pontos) > 0
    assert (pontos[:, 1] <= 1.001).all()


def test_parsear_amenidades_normaliza_e_trata_vazio():
    entrada = pd.Series(['["Wifi", " Kitchen", "wifi"]', None])
    resultado = parsear_amenidades(entrada)
    assert resultado.tolist() == [["kitchen", "wifi"], []]


def test_sinais_do_texto():
    nome = pd.Series(["Cobertura com vista mar", "Quarto simples"], index=[1, 2])
    descricao = pd.Series([None, "Luxury apartment"], index=[1, 2])
    palavras = {
        "cobertura": ["cobertura", "penthouse"],
        "vista_mar": ["vista mar"],
        "luxo": ["luxo", "luxury"],
    }
    resultado = sinais_do_texto(nome, descricao, palavras)
    assert resultado.columns.tolist() == [
        "texto_cobertura",
        "texto_vista_mar",
        "texto_luxo",
    ]
    assert resultado["texto_cobertura"].tolist() == [True, False]
    assert resultado["texto_vista_mar"].tolist() == [True, False]
    assert resultado["texto_luxo"].tolist() == [False, True]
    assert resultado.index.tolist() == [1, 2]


def test_amenidades_frequentes_respeita_os_limites():
    listas = pd.Series([["wifi", "tv"], ["wifi"], ["wifi", "pool"], ["wifi", "tv"]])
    assert amenidades_frequentes(listas, min_pct=0.3, max_pct=0.9) == ["tv"]


def test_colunas_de_amenidades():
    listas = pd.Series([["wifi", "air conditioning"], []], index=[7, 8])
    resultado = colunas_de_amenidades(listas, ["air conditioning", "wifi"])
    assert resultado.columns.tolist() == ["amen_air_conditioning", "amen_wifi"]
    assert resultado.loc[7].tolist() == [True, True]
    assert resultado.loc[8].tolist() == [False, False]


def test_criar_preprocessamento_binarias_e_categorias_raras(tmp_path):
    X = pd.DataFrame(
        {
            "area": [50.0, 70.0, 90.0, 60.0, 80.0],
            "bairro": ["A", "A", "A", "B", "C"],
            "superhost": pd.array([True, False, None, True, False], dtype="boolean"),
        }
    )
    prep = criar_preprocessamento(["area"], ["bairro"], ["superhost"], min_frequencia=2)
    saida = prep.fit_transform(X)
    # 1 numérica + "A" + "infrequente" (B e C) + 1 binária
    assert saida.shape == (5, 4)
    assert not np.isnan(saida).any()
    caminho = tmp_path / "prep.joblib"
    joblib.dump(prep, caminho)
    assert joblib.load(caminho).transform(X).shape == (5, 4)


def test_variaveis_cluster_transforma_e_preserva_o_indice():
    df = pd.DataFrame(
        {
            "accommodates": [1, 3],
            "bedrooms": [1.0, np.nan],
            "banheiros": [1.0, 2.0],
            "dist_orla_km": [0.0, 1.0],
            "minimum_nights": [1, 30],
            "n_amenidades": [10, 20],
            "calculated_host_listings_count": [1, 5],
            "room_type": ["Entire home/apt", "Private room"],
            "banheiro_compartilhado": [False, True],
            "amen_pool": [True, False],
        },
        index=[101, 202],
    )
    v = variaveis_cluster(df)

    assert v.shape == (2, 10)
    assert v.index.tolist() == [101, 202]
    assert v.loc[101, "hospedes"] == pytest.approx(np.log1p(1))
    assert v["imovel_inteiro"].tolist() == [1.0, 0.0]
    assert v["piscina"].tolist() == [1.0, 0.0]
    assert np.isnan(v.loc[202, "quartos"])
