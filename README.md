# airbnb_rio

[![CI](https://github.com/jhastoledo/airbnb_rio/actions/workflows/ci.yml/badge.svg)](https://github.com/jhastoledo/airbnb_rio/actions/workflows/ci.yml)

> Uma frase com o problema de negócio e o resultado principal.
> Exemplo: "Modelo que identifica funcionários com risco de saída, com recall de X% no teste."

**App:** <link do Streamlit Cloud> · **Relatório:** `reports/relatorio_final.html`

## Problema

Qual decisão o modelo apoia, para quem e por que isso importa.

## Dados

- **Fonte:** <link do dataset> (acesso em <data>)
- **Tamanho:** <linhas> linhas × <colunas> colunas
- **Alvo:** `<coluna>` — <descrição e proporção das classes>
- Dicionário completo em [`reports/dicionario_de_dados.md`](reports/dicionario_de_dados.md).

## Abordagem

1. **EDA** (`01_eda`) — principais achados.
2. **Feature engineering** (`02_feature_engineering`) — limpeza e features criadas.
3. **Modelagem** (`03_modelagem_baseline`, `04_tuning`) — modelos comparados, validação, métrica de seleção.
4. **Interpretabilidade** (`05_interpretabilidade`) — o que mais influencia a previsão.

## Resultados

| Modelo | Métrica principal | Outras métricas |
|---|---|---|
| Baseline (Dummy) | | |
| Modelo final | | |

![Figura principal](reports/figures/<figura>.png)

**Limitações:** o que o modelo não resolve e cuidados no uso.

## Como reproduzir

Requer Python 3.13.

```powershell
git clone https://github.com/jhastoledo/airbnb_rio.git
cd airbnb_rio
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
```

1. Baixe os dados da fonte acima para `data/raw/`.
2. Rode os notebooks de `notebooks/` na ordem (01 → 06).
3. App local: `.\.venv\Scripts\python.exe -m streamlit run app/main.py`
4. Testes: `.\.venv\Scripts\python.exe -m pytest`

## Estrutura

```
app/          app Streamlit
configs/      config.yaml (caminhos e parâmetros)
data/         raw · interim · processed
models/       pipeline final (.joblib)
notebooks/    01_eda … 06_relatorio_final
reports/      figuras, dicionário de dados e relatório
src/          código reutilizável (dados, features, modelos, avaliação)
tests/        testes (pytest)
```

## Autor

**Jhonnes Toledo** · [LinkedIn](https://www.linkedin.com/in/jhastoledo) · [GitHub](https://github.com/jhastoledo)
