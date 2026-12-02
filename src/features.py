"""Criação de features e divisão treino/teste.

As features específicas de cada projeto entram aqui como funções que recebem
e devolvem DataFrames, sem alterar o original (use df.copy()).
"""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.config import CONFIG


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


def dividir_treino_teste(
    df: pd.DataFrame,
    alvo: str | None = None,
    test_size: float | None = None,
    random_state: int | None = None,
    estratificar: bool | None = None,
):
    """Divide em X_treino, X_teste, y_treino, y_teste com os padrões do config.yaml.

    Parâmetros não informados vêm de `dados` no config.yaml
    (target_col, test_size, random_state, stratify).
    """
    cfg = CONFIG.get("dados", {})
    alvo = alvo or cfg.get("target_col")
    if not alvo:
        raise ValueError("Informe `alvo` ou preencha dados.target_col no config.yaml.")
    test_size = cfg.get("test_size", 0.2) if test_size is None else test_size
    random_state = cfg.get("random_state", 42) if random_state is None else random_state
    estratificar = cfg.get("stratify", False) if estratificar is None else estratificar

    X = df.drop(columns=[alvo])
    y = df[alvo]
    return train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y if estratificar else None,
    )


def criar_preprocessamento(
    colunas_num: list[str], colunas_cat: list[str]
) -> ColumnTransformer:
    """Pré-processamento padrão para dados tabulares (usado no NB03 e no NB04).

    Numéricas: mediana + StandardScaler. Categóricas: moda + OneHotEncoder
    (categorias novas na inferência viram zeros, sem erro). Fica dentro do
    Pipeline, então é ajustado só no treino de cada fold: sem vazamento.
    """
    numericas = Pipeline(
        [("imputar", SimpleImputer(strategy="median")), ("escalar", StandardScaler())]
    )
    categoricas = Pipeline(
        [
            ("imputar", SimpleImputer(strategy="most_frequent")),
            ("ohe", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    return ColumnTransformer(
        [("num", numericas, colunas_num), ("cat", categoricas, colunas_cat)]
    )
