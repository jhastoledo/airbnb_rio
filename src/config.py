"""
Carrega as configurações centralizadas do projeto a partir de configs/config.yaml.

Uso:
    from src.config import CONFIG, CAMINHOS, ROOT
    df = pd.read_csv(CAMINHOS.dados_raw / CAMINHOS.dados_brutos)
    alvo = CONFIG["dados"]["target_col"]

CAMINHOS devolve:
  • pastas (valor sem extensão, ex.: "data/raw/") → Path absoluto a partir da raiz
  • arquivos (valor com extensão, ex.: "dados.csv") → o nome, como texto
"""

from pathlib import Path

import yaml

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

# src/config.py -> parents[1] = raiz do projeto
ROOT = Path(__file__).resolve().parents[1]
ARQUIVO_CONFIG = ROOT / "configs" / "config.yaml"


def _carregar_yaml(caminho: Path) -> dict:
    if not caminho.exists():
        raise FileNotFoundError(f"[config.py] Arquivo não encontrado: {caminho}")
    with open(caminho, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


_config = _carregar_yaml(ARQUIVO_CONFIG)


class _Caminhos:
    """Acesso por atributo às chaves de `caminhos` do config.yaml."""

    def __getattr__(self, chave: str):
        caminhos = _config.get("caminhos", {})
        if chave not in caminhos:
            raise AttributeError(
                f"Caminho '{chave}' não encontrado em config.yaml.\n"
                f"Chaves disponíveis: {list(caminhos.keys())}"
            )
        valor = str(caminhos[chave])
        if Path(valor).suffix:  # tem extensão -> é arquivo
            return valor
        return ROOT / valor

    def __dir__(self):
        return list(_config.get("caminhos", {}).keys())


CONFIG = _config
CAMINHOS = _Caminhos()
