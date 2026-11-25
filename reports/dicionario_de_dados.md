# 📚 Dicionário de Dados

> **Projeto:** [Nome do Projeto]
> **Dataset:** [Nome do Dataset]
> **Fonte:** [Origem dos dados — ex: Kaggle, API, banco interno]
> **Última atualização:** [DD/MM/AAAA]
> **Responsável:** Jhonnes Toledo

---

## 📋 Visão Geral do Dataset

| Atributo | Valor |
|---|---|
| **Total de linhas** | [N] |
| **Total de colunas** | [N] |
| **Período coberto** | [Data início] a [Data fim] |
| **Nível de granularidade** | [ex: por transação, por cliente, por dia] |
| **Formato original** | [CSV / Parquet / JSON / SQL] |
| **Tamanho em disco** | [ex: 45 MB] |

---

## 🗃️ Dicionário de Variáveis

| Variável | Tipo | Descrição | Valores Possíveis | Valores Nulos | Observações |
|---|---|---|---|---|---|
| `id` | `int` | Identificador único do registro | Inteiros positivos sequenciais | Não | Chave primária — não usar como feature |
| `data_referencia` | `datetime` | Data de referência do registro | Formato: `YYYY-MM-DD` | Não | Granularidade diária |
| `categoria` | `str` | Categoria principal do item | `A`, `B`, `C`, `D` | Sim (~2%) | Verificar encoding antes de modelar |
| `valor` | `float` | Valor monetário da transação (R$) | Números reais positivos | Não | Presença de outliers — verificar distribuição |
| `quantidade` | `int` | Quantidade de unidades | Inteiros ≥ 0 | Não | Zeros representam cancelamentos |
| `status` | `str` | Status atual do registro | `ativo`, `inativo`, `pendente` | Não | Variável alvo em modelos de churn |
| `regiao` | `str` | Região geográfica | `Norte`, `Sul`, `Sudeste`, `Nordeste`, `Centro-Oeste` | Sim (<1%) | Baseado em CEP — pode conter erros de geocoding |
| `flag_fraude` | `bool` | Indica se a transação foi identificada como fraude | `True`, `False` | Não | **Variável alvo** — altamente desbalanceada (~0.17%) |
| `score_cliente` | `float` | Score de crédito do cliente | 0.0 a 1000.0 | Sim (~8%) | Gerado internamente — escala proprietária |
| `canal` | `str` | Canal de origem da transação | `web`, `mobile`, `loja_fisica`, `call_center` | Não | Alta correlação com `horario_transacao` |

---

## 🎯 Variável Alvo (Target)

| Atributo | Detalhe |
|---|---|
| **Nome da variável** | `flag_fraude` |
| **Tipo** | Binária (`bool`) |
| **Distribuição** | ~0.17% positivos (fraude) — dataset desbalanceado |
| **Codificação** | `True = 1` (fraude), `False = 0` (legítimo) |
| **Estratégia recomendada** | SMOTE / class_weight / threshold tuning |

---

## ⚠️ Observações Gerais

- **Dados sensíveis:** Este dataset contém informações financeiras. Garantir conformidade com LGPD antes de qualquer publicação.
- **Outliers:** A variável `valor` apresenta outliers significativos — investigar antes de normalizar.
- **Leakage potencial:** Verificar se variáveis geradas após a fraude estão presentes no dataset (ex: `status_pos_analise`).
- **Cardinalidade alta:** Variáveis com cardinalidade > 50 categorias podem precisar de embeddings ou target encoding.
- **Dados temporais:** Respeitar a ordem cronológica ao dividir treino/teste para evitar data leakage.

---

## 🔄 Transformações Aplicadas

| Variável | Transformação | Justificativa |
|---|---|---|
| `valor` | Log1p | Reduz o impacto de outliers na distribuição |
| `score_cliente` | Imputação pela mediana | Preenche os 8% de nulos sem introduzir bias |
| `categoria` | One-Hot Encoding | Cardinalidade baixa (4 categorias) |
| `data_referencia` | Extração de features | Mês, dia da semana, trimestre, é_final_de_semana |

---

## 📎 Fontes e Referências

- [Link para a fonte original do dataset]
- [Link para paper ou documentação relacionada]
- [Link para notebook de EDA correspondente](../notebooks/01_eda.ipynb)

---

*Template desenvolvido por **Jhonnes Toledo** — reutilizável para qualquer projeto de Ciência de Dados.*
