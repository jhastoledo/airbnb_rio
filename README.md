# Quanto vale uma diária no Rio? Previsão de preços do Airbnb

[![CI](https://github.com/jhastoledo/airbnb_rio/actions/workflows/ci.yml/badge.svg)](https://github.com/jhastoledo/airbnb_rio/actions/workflows/ci.yml) [![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://airbnb-rio-jhonnes.streamlit.app/) ![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white) ![scikit-learn](https://img.shields.io/badge/scikit--learn-1.8-F7931E?logo=scikitlearn&logoColor=white) ![LightGBM](https://img.shields.io/badge/LightGBM-4.7-2E8B57) ![Optuna](https://img.shields.io/badge/Optuna-5.1-4B8BBE) ![SHAP](https://img.shields.io/badge/SHAP-0.54-FF0055) ![Dados](https://img.shields.io/badge/dados-Inside%20Airbnb-lightgrey) ![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)

> Modelo que estima o preço da diária de um **anúncio novo** do Airbnb no Rio de Janeiro a partir do cadastro: tamanho, localização, tipo e amenidades. No teste, metade das previsões erra menos de **27%**, contra 44% de um chute pela mediana. Nos anúncios com preço validado por avaliações, o erro típico cai para **25%**.

**App:** [abrir o simulador](https://airbnb-rio-jhonnes.streamlit.app/) · **Relatório:** [ver online](https://jhastoledo.github.io/airbnb_rio/reports/relatorio_final.html)

## Destaques

- **Validação agrupada por anfitrião:** nenhum anfitrião aparece no treino e no teste ao mesmo tempo, para o modelo não "reconhecer" anúncios do mesmo dono.
- **Feature geográfica própria:** a distância até a orla, calculada com uma BallTree (haversine) sobre os pontos da costa extraídos dos contornos dos bairros.
- **Interpretabilidade com SHAP:** o que define o preço, o formato de cada efeito e um mapa do prêmio de localização.
- **Diagnóstico honesto do erro:** os piores erros são **preços de bloqueio** ("Não estamos mais alugando" a R\$ 10 mil). São 4% do teste e concentram 38% do erro quadrático.
- **Perfis de anúncio com KMeans,** formados sem o preço e validados por ele (ε² = 0,30).

## Problema

Quem anuncia um imóvel pela primeira vez não tem histórico para saber quanto cobrar. Cobrar caro demais deixa o calendário vazio, e cobrar barato demais deixa dinheiro na mesa. O modelo responde: **anúncios com estas características costumam cobrar quanto?** Por isso ele usa só o que existe no cadastro, sem avaliações, ocupação ou receita.

## Dados

- **Fonte:** [Inside Airbnb](https://insideairbnb.com/get-the-data/), Rio de Janeiro, coleta de 22/09/2026 (licença CC BY 4.0)
- **Tamanho:** 48.247 anúncios × 90 colunas → **43.847** depois do filtro de preço (R\$ 30 a R\$ 10.000)
- **Alvo:** `preco`, a diária anunciada em reais; o modelo aprende o `log1p` do preço
- **Features:** 115 colunas (11 numéricas, 3 categóricas e 101 binárias, sendo 96 amenidades)
- Dicionário completo em [`reports/dicionario_de_dados.md`](reports/dicionario_de_dados.md)

## Abordagem

| Notebook | Etapa | Principais decisões |
|------------------------|------------------------|------------------------|
| `01_eda` | Exploração | 90 colunas classificadas (13 mantidas, 70 descartadas); vazamento removido; testes de Kruskal-Wallis, Mann-Whitney e V de Cramér |
| `02_feature_engineering` | Features | distância até a orla, 96 amenidades, sinais do texto; split agrupado por anfitrião (34.815 / 9.032) |
| `03_modelagem_baseline` | Baseline | 5 modelos na validação cruzada agrupada; métrica principal RMSLE |
| `04_tuning` | Tuning | LightGBM com Optuna (30 tentativas); avaliação única no teste |
| `05_interpretabilidade` | SHAP e erros | erros por segmento, SHAP global e local, piores erros, experimento de limpeza |
| `06_clusterizacao` | Perfis | KMeans com k = 5 em 10 variáveis, sem o preço; estabilidade no teste e entre sementes |
| `07_relatorio_final` | Relatório | resumo executivo em HTML |

## Resultados

**Validação cruzada agrupada (5 folds, RMSLE):** Dummy 0,768 · Ridge 0,523 · Random Forest 0,512 · HistGradientBoosting 0,495 · LightGBM 0,495 → **LightGBM ajustado 0,487**

**Teste (avaliado uma única vez):**

| Modelo | RMSLE | MdAPE | MAE | R² |
|---------------|---------------|---------------|---------------|---------------|
| Dummy (mediana) | 0,808 | 43,5% | R\$ 451 | −0,08 |
| LightGBM padrão | 0,504 | 27,6% | R\$ 298 | 0,52 |
| **LightGBM ajustado** | **0,498** | **26,9%** | **R\$ 295** | **0,52** |
| LightGBM ajustado, só anúncios avaliados | 0,444 | 24,9% | R\$ 229 | 0,48 |

![Preço real x previsto no teste](reports/figures/36_teste_real_previsto.png)

**Onde confiar:** entre R\$ 100 e R\$ 3 mil previstos, o viés mediano fica entre +3% e +6%. O modelo funciona melhor para imóveis inteiros (erro típico de 25%) do que para quartos (37% a 44%).

## O que define o preço

![Importância das variáveis (SHAP)](reports/figures/39_shap_importancia.png)

- **Tamanho** (efeito típico de ±31%) e **localização** (±23%) dominam. Quartos saturam a partir de 5.
- **O "pé na areia" vale até +30%,** mas o efeito some entre 500 m e 1 km da orla.
- **O mesmo imóvel custa cerca de 2x mais no Leblon** (+55%) do que no Centro (−26%).
- **Piscina** (até +25%) e **estacionamento** (até +14%) são as amenidades que mais pesam.
- **O aluguel mensal é outro mercado:** com mínimo de 30 noites, a diária cai de 20% a 30%.

![Prêmio de localização](reports/figures/42_shap_localizacao.png)

## Perfis de anúncio

| Perfil                            | Fatia | Diária mediana |
|-----------------------------------|-------|----------------|
| Quarto com banheiro compartilhado | 8%    | R\$ 230        |
| Quarto privado                    | 10%   | R\$ 325        |
| Apartamento compacto              | 49%   | R\$ 394        |
| Condomínio com piscina            | 12%   | R\$ 550        |
| Apartamento grande                | 21%   | R\$ 881        |

![Preço por perfil](reports/figures/47_preco_por_perfil.png)

Quatro perfis são estáveis entre sementes do KMeans; o quinto (quarto privado) empata com uma divisão alternativa de inércia praticamente igual.

## Limitações e próximos passos

- **O alvo é o preço anunciado, não o praticado.** Preços de bloqueio e cadastros errados inflam o erro.
- **Faltam fotos, qualidade do imóvel e sazonalidade** (Réveillon, Carnaval), que pesam no preço real.
- **A perda Huber** ganhou nos 5 folds da validação (cerca de 0,5% no RMSLE) e entra num próximo retreino.

## Como reproduzir

Requer Python 3.13.

``` powershell
git clone https://github.com/jhastoledo/airbnb_rio.git
cd airbnb_rio
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
```

1.  Baixe o `listings.csv.gz` do Rio de Janeiro no [Inside Airbnb](https://insideairbnb.com/get-the-data/) para `data/raw/`.
2.  Rode os notebooks de `notebooks/` na ordem (01 → 07).
3.  App local: `.\.venv\Scripts\python.exe -m streamlit run app/main.py`
4.  Testes: `.\.venv\Scripts\python.exe -m pytest`

## Estrutura

```
app/          app Streamlit (simulador de preço)
configs/      config.yaml (caminhos e parâmetros)
data/         raw · interim · processed
models/       pipeline_final.joblib, clusterizacao.joblib e metadados
notebooks/    01_eda … 07_relatorio_final
reports/      figuras, dicionário de dados, insights e relatório
src/          código reutilizável (dados, features, modelos, avaliação)
tests/        testes (pytest)
```

## Autor

<h3>Jhonnes Amaral Soares Toledo</h3>

<a href="https://www.linkedin.com/in/jhostoledo/">
  <img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" />
</a>
<a href="https://github.com/jhastoledo">
  <img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" />
</a>
<a href="https://jhonnestoledo.com.br/">
  <img src="https://img.shields.io/badge/Website-181717?style=for-the-badge&logo=googlechrome&logoColor=white" />
</a>
