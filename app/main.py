"""Airbnb Rio — App Streamlit (entry point).

Rodar localmente (na raiz do projeto, com o .venv ativo):
    streamlit run app/main.py
"""

import sys
from pathlib import Path

import streamlit as st
from style import aplicar_estilo

# O pipeline salvo guarda uma referência a src.features.para_float, e as páginas
# importam do src. O Streamlit Cloud não instala o pacote src (não roda
# pip install -e .), então a raiz do repositório entra no caminho de importação
# aqui, antes de qualquer página rodar.
RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

st.set_page_config(
    page_title="Quanto vale uma diária no Rio?",
    page_icon="🏖️",
    layout="wide",
)
aplicar_estilo()

paginas = [
    st.Page("pages/1_simulador.py", title="Simulador de preço", icon="🏖️", default=True),
    st.Page("pages/2_o_modelo.py", title="Como o modelo funciona", icon="🧠"),
]
st.navigation(paginas).run()
