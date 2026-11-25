from pathlib import Path

import pytest

from src.config import CAMINHOS, CONFIG, ROOT


def test_root_contem_configs():
    assert (ROOT / "configs" / "config.yaml").exists()


def test_config_tem_secoes_principais():
    for secao in ("projeto", "caminhos", "dados"):
        assert secao in CONFIG


def test_pasta_vira_path_absoluto_na_raiz():
    assert isinstance(CAMINHOS.dados_raw, Path)
    assert CAMINHOS.dados_raw == ROOT / "data" / "raw"


def test_arquivo_vira_texto():
    assert isinstance(CAMINHOS.dados_brutos, str)


def test_chave_inexistente_da_erro_claro():
    with pytest.raises(AttributeError, match="não encontrado"):
        _ = CAMINHOS.chave_que_nao_existe
