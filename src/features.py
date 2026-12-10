"""Criação de features e divisão treino/teste.

As features específicas de cada projeto entram aqui como funções que recebem
e devolvem DataFrames, sem alterar o original (use df.copy()).
"""

import json
import re
from collections import Counter

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.neighbors import BallTree
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from src.config import CONFIG

RAIO_TERRA_KM = 6371.0


def converter_preco(serie: pd.Series) -> pd.Series:
    """Converte preços em texto ("$1,173.25") para float (1173.25).

    O Inside Airbnb grava o preço com "$" e vírgula de milhar, mesmo quando a
    moeda é o real. Vazios continuam NaN; texto que não seja preço também vira NaN.
    """
    if pd.api.types.is_numeric_dtype(serie):
        return serie.astype("float64")
    limpo = serie.str.replace(r"[$,\s]", "", regex=True)
    return pd.to_numeric(limpo, errors="coerce").astype("float64")


def converter_booleano(serie: pd.Series) -> pd.Series:
    """Converte 't'/'f' do Inside Airbnb para True/False. Vazios continuam NaN."""
    return serie.map({"t": True, "f": False}).astype("boolean")


def extrair_banheiros(serie: pd.Series) -> pd.DataFrame:
    """Separa o texto de banheiros em número e flag de banheiro compartilhado.

    "1.5 baths" -> 1.5; "Half-bath" -> 0.5; "2 shared baths" -> 2 e compartilhado.
    Vazio continua vazio nas duas colunas.
    """
    texto = serie.str.lower()
    numero = texto.str.extract(r"(\d+(?:\.\d+)?)", expand=False).astype("float64")
    meio = texto.str.contains("half", na=False)
    numero = numero.mask(numero.isna() & meio, 0.5)
    compartilhado = texto.str.contains("shared", na=False).astype("boolean")
    compartilhado[serie.isna()] = pd.NA
    return pd.DataFrame(
        {"banheiros": numero, "banheiro_compartilhado": compartilhado},
        index=serie.index,
    )


def tempo_como_anfitriao(anos: pd.Series, meses: pd.Series) -> pd.Series:
    """Converte anos e meses de experiência em anfitrião para float (anos)."""
    anos = anos.fillna(0)
    meses = meses.fillna(0)
    return (anos + meses / 12).astype("float64")


def pontos_da_orla(
    bairros, nomes: list[str], margem_graus: float = 0.0005
) -> np.ndarray:
    """Pontos (lat, lon) da costa dos bairros indicados, tirados do contorno da cidade.

    `bairros` é o GeoDataFrame do neighbourhoods.geojson. A costa é o contorno
    externo do maior polígono da cidade (o continente, sem as ilhas); fica só o
    trecho que encosta nos bairros da lista. Devolve um array (n, 2) em graus.
    Cada coordenada vem como (lon, lat) ou (lon, lat, altitude): fica só (lat, lon).
    """
    cidade = bairros.geometry.union_all()
    continente = max(getattr(cidade, "geoms", [cidade]), key=lambda p: p.area)
    praias = bairros.loc[bairros["neighbourhood"].isin(nomes)].geometry.union_all()
    costa = continente.exterior.intersection(praias.buffer(margem_graus))
    coordenadas = [
        ponto for linha in getattr(costa, "geoms", [costa]) for ponto in linha.coords
    ]
    return np.array([(ponto[1], ponto[0]) for ponto in coordenadas])


def distancia_ate_orla_km(
    lat: pd.Series, lon: pd.Series, pontos_orla: np.ndarray
) -> pd.Series:
    """Distância em km de cada ponto até o ponto mais próximo da orla (haversine)."""
    arvore = BallTree(np.radians(pontos_orla), metric="haversine")
    consulta = np.radians(np.column_stack([lat, lon]))
    distancia, _ = arvore.query(consulta, k=1)
    return pd.Series(
        distancia[:, 0] * RAIO_TERRA_KM, index=lat.index, name="dist_orla_km"
    )


def parsear_amenidades(serie: pd.Series) -> pd.Series:
    """Converte o texto JSON das amenidades em listas de nomes normalizados.

    '["Wifi", " Kitchen"]' -> ["kitchen", "wifi"]: minúsculas, sem espaços nas
    pontas, sem repetidos e em ordem alfabética. Vazio vira lista vazia.
    """
    return (
        serie.fillna("[]")
        .map(json.loads)
        .map(lambda itens: sorted({item.strip().lower() for item in itens}))
    )


def sinais_do_texto(
    nome: pd.Series, descricao: pd.Series, palavras: dict[str, list[str]]
) -> pd.DataFrame:
    """Uma flag por grupo de palavras-chave, procuradas no título e na descrição.

    `palavras` mapeia o nome da flag para os termos que a ativam, por exemplo
    {"cobertura": ["cobertura", "penthouse"]} -> coluna texto_cobertura.
    """
    texto = (nome.fillna("") + " " + descricao.fillna("")).str.lower()
    flags = {
        f"texto_{chave}": texto.str.contains(
            "|".join(map(re.escape, termos)), regex=True
        )
        for chave, termos in palavras.items()
    }
    return pd.DataFrame(flags, index=nome.index)


def amenidades_frequentes(
    listas: pd.Series, min_pct: float, max_pct: float
) -> list[str]:
    """Amenidades presentes numa fração entre min_pct e max_pct dos anúncios.

    Use só no treino: a lista escolhida é aplicada depois ao teste e ao app.
    """
    contagem = Counter(item for lista in listas for item in lista)
    total = len(listas)
    return sorted(a for a, n in contagem.items() if min_pct <= n / total <= max_pct)


def colunas_de_amenidades(listas: pd.Series, amenidades: list[str]) -> pd.DataFrame:
    """Uma coluna booleana por amenidade escolhida, com o nome amen_<amenidade>."""
    conjuntos = listas.map(set)
    colunas = {
        "amen_" + re.sub(r"\W+", "_", amenidade).strip("_"): conjuntos.map(
            lambda itens, a=amenidade: a in itens
        )
        for amenidade in amenidades
    }
    return pd.DataFrame(colunas, index=listas.index)


def dividir_treino_teste(
    df: pd.DataFrame,
    alvo: str | None = None,
    test_size: float | None = None,
    random_state: int | None = None,
    estratificar: bool | None = None,
    grupo: str | None = None,
):
    """Divide o DataFrame em treino e teste (X_treino, X_teste, y_treino, y_teste) com os padrões do config.yaml.

    Parâmetros não informados vêm de `dados` no config.yaml
    (target_col, test_size, random_state, stratify).

    Com `grupo` (ex.: "host_id"), todas as linhas de um mesmo grupo ficam do
    mesmo lado, via GroupShuffleSplit. A proporção do teste fica perto de
    test_size, mas não exata, porque os grupos têm tamanhos diferentes.
    """
    cfg = CONFIG.get("dados", {})
    alvo = alvo or cfg.get("target_col")
    if not alvo:
        raise ValueError("É preciso informar o nome da coluna alvo (target_col).")
    test_size = cfg.get("test_size, 0.2") if test_size is None else test_size
    random_state = cfg.get("random_state", 42) if random_state is None else random_state
    estratificar = cfg.get("stratify", False) if estratificar is None else estratificar

    X = df.drop(columns=[alvo])
    y = df[alvo]
    if grupo is not None:
        divisor = GroupShuffleSplit(
            n_splits=1, test_size=test_size, random_state=random_state
        )
        idx_treino, idx_teste = next(divisor.split(X, y, groups=df[grupo]))
        return (
            X.iloc[idx_treino],
            X.iloc[idx_teste],
            y.iloc[idx_treino],
            y.iloc[idx_teste],
        )
    return train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y if estratificar else None,
    )


def para_float(X):
    """Converte para float64; o booleano do pandas com <NA> vira 1.0, 0.0 e NaN."""
    return X.astype("float64")


def criar_preprocessamento(
    colunas_num: list[str],
    colunas_cat: list[str],
    colunas_bin: list[str] | None = None,
    min_frequencia: int | None = None,
) -> ColumnTransformer:
    """Pré-processamento padrão para dados tabulares (usado no NB03 e NB04).

    Numéricas: mediana + StandardScaler. Categóricas: moda + OneHotEncoder; com
    'min_frequencia', categorias com menos exemplos no treino viram uma coluna
    "infrequente" (e categorias novas também). Binárias: float + moda.
    Fica dentro do Pipeline, então é ajustado no treno de cada fold.
    """
    numericas = Pipeline(
        [("imputar", SimpleImputer(strategy="median")), ("escalar", StandardScaler())]
    )
    if min_frequencia:
        ohe = OneHotEncoder(
            handle_unknown="infrequent_if_exist",
            min_frequency=min_frequencia,
            sparse_output=False,
        )
    else:
        ohe = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    categoricas = Pipeline(
        [("imputar", SimpleImputer(strategy="most_frequent")), ("ohe", ohe)]
    )
    binarias = Pipeline(
        [
            ("float", FunctionTransformer(para_float)),
            ("imputar", SimpleImputer(strategy="most_frequent")),
        ]
    )
    return ColumnTransformer(
        [
            ("num", numericas, colunas_num),
            ("cat", categoricas, colunas_cat),
            ("bin", binarias, colunas_bin or []),
        ]
    )


def variaveis_cluster(df: pd.DataFrame) -> pd.DataFrame:
    """Variáveis da clusterização dos anúncios (Etapa 9), sem o preço.

    Contagens e distâncias de cauda longa entram em log1p, para que poucos
    anúncios extremos não dominem as distâncias do KMeans. Booleanos viram
    0/1 (NaN onde faltar; o imputador do pipeline completa).
    """
    return pd.DataFrame(
        {
            "hospedes": np.log1p(df["accommodates"]),
            "quartos": np.log1p(df["bedrooms"]),
            "banheiros": np.log1p(df["banheiros"]),
            "dist_orla": np.log1p(df["dist_orla_km"]),
            "minimo_noites": np.log1p(df["minimum_nights"]),
            "n_amenidades": df["n_amenidades"],
            "anuncios_anfitriao": np.log1p(df["calculated_host_listings_count"]),
            "imovel_inteiro": df["room_type"].eq("Entire home/apt").astype("float64"),
            "banheiro_compartilhado": df["banheiro_compartilhado"].astype("float64"),
            "piscina": df["amen_pool"].astype("float64"),
        },
        index=df.index,
    )
