"""Leitura e gravação dos dados do projeto (data/raw, data/processed)."""

import zipfile
from pathlib import Path

import pandas as pd

from src.config import CAMINHOS

_LEITORES = {
    ".csv": pd.read_csv,
    ".parquet": pd.read_parquet,
    ".xlsx": pd.read_excel,
    ".xls": pd.read_excel,
}

# Compressões que o pd.read_csv abre sozinho (compression="infer", o padrão)
_COMPRESSOES = (".gz", ".bz2", ".xz", ".zst")


def _extensao(caminho: Path) -> str:
    """Extensão do formato, ignorando a compressão: 'listings.csv.gz' -> '.csv'."""
    sufixos = [s.lower() for s in caminho.suffixes]
    if not sufixos:
        return ""
    if len(sufixos) >= 2 and sufixos[-1] in _COMPRESSOES:
        return sufixos[-2]
    return sufixos[-1]


def _ler_zip(caminho: Path, arquivo: str | None = None, **kwargs) -> pd.DataFrame:
    """Lê um arquivo de dados (CSV, Parquet ou Excel) de dentro de um .zip.

    Se o zip tiver um único arquivo de dados, ele é escolhido sozinho.
    Com vários, informe qual em `arquivo` (o caminho como aparece dentro do zip).
    """
    with zipfile.ZipFile(caminho) as zf:
        nomes = [
            n
            for n in zf.namelist()
            if not n.endswith("/") and not n.startswith("__MACOSX/")
        ]
        if arquivo is None:
            dados = [n for n in nomes if Path(n).suffix.lower() in _LEITORES]
            if len(dados) != 1:
                raise ValueError(
                    f"Informe arquivo='...'. O zip {caminho.name} contém: {nomes}"
                )
            arquivo = dados[0]
        if arquivo not in nomes:
            raise ValueError(f"'{arquivo}' não está em {caminho.name}: {nomes}")
        leitor = _LEITORES.get(Path(arquivo).suffix.lower())
        if leitor is None:
            raise ValueError(f"Formato não suportado dentro do zip: '{arquivo}'")
        with zf.open(arquivo) as conteudo:
            return leitor(conteudo, **kwargs)


def ler_arquivo(caminho: str | Path, **kwargs) -> pd.DataFrame:
    """Lê CSV, Parquet ou Excel conforme a extensão.

    Também lê CSV comprimido (.csv.gz, .csv.bz2, .csv.xz, .csv.zst) e arquivos
    dentro de um .zip (com vários, passe arquivo="nome_dentro_do_zip.csv").
    """
    caminho = Path(caminho)
    extensao = _extensao(caminho)
    if extensao == ".zip":
        return _ler_zip(caminho, **kwargs)
    comprimido = caminho.suffix.lower() in _COMPRESSOES
    if comprimido and extensao != ".csv":
        raise ValueError(
            f"Compressão '{caminho.suffix}' só é suportada para CSV ({caminho.name})"
        )
    leitor = _LEITORES.get(extensao)
    if leitor is None:
        raise ValueError(f"Formato não suportado: '{extensao}' ({caminho.name})")
    return leitor(caminho, **kwargs)


def carregar_bruto(nome: str | None = None, **kwargs) -> pd.DataFrame:
    """Lê o dataset bruto de data/raw/ (CSV, CSV comprimido, Parquet, Excel ou .zip).

    Sem `nome`, usa caminhos.dados_brutos do config.yaml.
    Argumentos extras vão para o leitor (ex.: sep=";", encoding="latin-1") e,
    num .zip com vários arquivos, arquivo="nome_dentro_do_zip.csv".
    """
    nome = nome or CAMINHOS.dados_brutos
    if "<" in nome:
        raise ValueError("Preencha caminhos.dados_brutos em configs/config.yaml.")
    return ler_arquivo(CAMINHOS.dados_raw / nome, **kwargs)


def salvar_processado(
    df: pd.DataFrame, nome: str, pasta: str | Path | None = None
) -> Path:
    """Salva em data/processed/ (Parquet por padrão; CSV se o nome terminar em .csv)."""
    pasta = Path(pasta) if pasta else CAMINHOS.dados_processed
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / nome
    if caminho.suffix.lower() == ".csv":
        df.to_csv(caminho, index=False)
    else:
        df.to_parquet(caminho, index=False)
    return caminho


def carregar_processado(
    nome: str, pasta: str | Path | None = None, **kwargs
) -> pd.DataFrame:
    """Lê um arquivo de data/processed/."""
    pasta = Path(pasta) if pasta else CAMINHOS.dados_processed
    return ler_arquivo(pasta / nome, **kwargs)
