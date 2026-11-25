"""<PROJETO> — App Streamlit (entry point). Ajuste título, ícone e páginas.

Rodar localmente (na raiz do projeto, com o .venv ativo):
    streamlit run app/main.py
"""

import streamlit as st
from style import aplicar_estilo

st.set_page_config(
    page_title="<TÍTULO DO PROJETO>",
    page_icon="📊",
    layout="wide",
)
aplicar_estilo()

# ── Navegação entre páginas (arquivos em app/pages/) ─────────────
paginas = [
    st.Page("pages/1_visao_geral.py", title="Visão Geral", icon="📊"),
    st.Page("pages/2_modelo.py", title="Modelo", icon="🧠"),
    st.Page("pages/3_inferencia.py", title="Inferência", icon="🎯"),
]
nav = st.navigation(paginas)
nav.run()
