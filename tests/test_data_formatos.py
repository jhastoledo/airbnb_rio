import gzip
import zipfile
from pathlib import Path

import pandas as pd
import pytest

from src.data import _extensao, ler_arquivo

CSV = "id;valor\n1;10\n2;20\n"


@pytest.mark.parametrize(
    ("nome", "esperado"),
    [
        ("dados.csv", ".csv"),
        ("listings.csv.gz", ".csv"),
        ("dados.v2.csv", ".csv"),
        ("base.parquet", ".parquet"),
        ("creditcard.zip", ".zip"),
        ("dados.csv.zip", ".zip"),
        ("sem_extensao", ""),
    ],
)
def test_extensao_ignora_compressao(nome, esperado):
    assert _extensao(Path(nome)) == esperado


def test_csv_gz(tmp_path):
    caminho = tmp_path / "listings.csv.gz"
    with gzip.open(caminho, "wt", encoding="utf-8") as f:
        f.write(CSV)
    assert ler_arquivo(caminho, sep=";")["valor"].sum() == 30


def test_parquet_comprimido_da_erro_claro(tmp_path):
    caminho = tmp_path / "base.parquet.gz"
    caminho.write_bytes(b"qualquer coisa")
    with pytest.raises(ValueError, match="só é suportada para CSV"):
        ler_arquivo(caminho)


def test_zip_com_um_csv(tmp_path):
    caminho = tmp_path / "dados.zip"
    with zipfile.ZipFile(caminho, "w") as zf:
        zf.writestr("pasta/dados.csv", CSV)
    assert ler_arquivo(caminho, sep=";").shape == (2, 2)


def test_zip_com_varios_arquivos_exige_nome(tmp_path):
    caminho = tmp_path / "dados.zip"
    with zipfile.ZipFile(caminho, "w") as zf:
        zf.writestr("a.csv", CSV)
        zf.writestr("b.csv", CSV)
        zf.writestr("leia-me.txt", "info")
    with pytest.raises(ValueError, match="Informe arquivo"):
        ler_arquivo(caminho, sep=";")
    assert ler_arquivo(caminho, arquivo="b.csv", sep=";")["valor"].sum() == 30


def test_zip_com_parquet(tmp_path):
    origem = tmp_path / "x.parquet"
    pd.DataFrame({"a": [1, 2, 3]}).to_parquet(origem)
    caminho = tmp_path / "x.zip"
    with zipfile.ZipFile(caminho, "w") as zf:
        zf.write(origem, "x.parquet")
    assert ler_arquivo(caminho)["a"].tolist() == [1, 2, 3]


def test_zip_ignora_pasta_macosx(tmp_path):
    caminho = tmp_path / "mac.zip"
    with zipfile.ZipFile(caminho, "w") as zf:
        zf.writestr("dados.csv", CSV)
        zf.writestr("__MACOSX/._dados.csv", "lixo")
    assert len(ler_arquivo(caminho, sep=";")) == 2
