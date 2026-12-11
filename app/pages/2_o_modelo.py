"""Página: como o modelo funciona, com as métricas e os principais achados."""

import streamlit as st

from utils import DADOS, ROOT, carregar_json, reais

FIGURAS = ROOT / "reports" / "figures"
RELATORIO_URL = "https://jhastoledo.github.io/airbnb_rio/reports/relatorio_final.html"
REPO_URL = "https://github.com/jhastoledo/airbnb_rio"

metadados = carregar_json(ROOT / "models" / "metadados_modelo.json")
teste = metadados["metricas_teste"]
colunas = carregar_json(DADOS / "colunas_modelo.json")

st.markdown("<span class='kicker'>Airbnb Rio · Método</span>", unsafe_allow_html=True)
st.title("Como o modelo funciona")
n_variaveis = sum(len(colunas[g]) for g in ("numericas", "categoricas", "binarias"))
n_teste = f"{metadados['n_teste']:,}".replace(",", ".")
st.markdown(
    f"Um **LightGBM** aprendeu o logaritmo do preço da diária a partir de {n_variaveis} "
    "características do cadastro. A validação separou os anúncios por anfitrião, "
    "para o modelo não reconhecer o dono em vez de aprender o mercado, e o teste "
    f"final usou {n_teste} anúncios que ele nunca viu."
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Erro típico (MdAPE)", f"{teste['MdAPE']:.1%}".replace(".", ","))
c2.metric("Erro médio (MAE)", reais(teste["MAE"]))
c3.metric("RMSLE no teste", f"{teste['RMSLE']:.3f}".replace(".", ","))
c4.metric("Chute pela mediana", "43,5%", "erro típico sem modelo", delta_color="off")

st.link_button("Ler o relatório completo", RELATORIO_URL, type="primary")

st.subheader("O que define o preço")
st.markdown(
    "Tamanho (efeito típico de ±31%) e localização (±23%) dominam. O prêmio da "
    "praia vale até +30%, mas some entre 500 m e 1 km da orla, e o mesmo imóvel "
    "custa cerca de 2 vezes mais no Leblon do que no Centro."
)
st.image(str(FIGURAS / "39_shap_importancia.png"), width="stretch")
st.image(str(FIGURAS / "42_shap_localizacao.png"), width="stretch")

st.subheader("Cinco perfis de anúncio")
st.markdown(
    "O KMeans agrupou os anúncios por tamanho, tipo, distância da orla e estrutura, "
    "sem olhar o preço. Mesmo assim, os perfis saem em escada de preço."
)
st.image(str(FIGURAS / "47_preco_por_perfil.png"), width="stretch")

st.subheader("Limitações")
st.markdown(
    "- O alvo é o preço **anunciado**, não o praticado: preços de bloqueio e "
    "cadastros errados inflam o erro.\n"
    "- Faltam fotos, qualidade do imóvel e sazonalidade (Réveillon, Carnaval).\n"
    "- A previsão é mais confiável entre R$ 100 e R$ 3 mil por noite."
)
st.caption(
    f"Dados: Inside Airbnb, Rio de Janeiro, coleta de 22/09/2026 (CC BY 4.0). "
    f"Código no [GitHub]({REPO_URL}). Treino: {metadados['data_treino'][:10]}."
)
