"""Página: Visão Geral — substitua pelo conteúdo do projeto."""

import streamlit as st
from style import CORES

st.title("📊 Visão Geral")
st.markdown(
    "<div class='card'>Página de exemplo do template. Use para o contexto do "
    "problema, os dados e os principais números do projeto.</div>",
    unsafe_allow_html=True,
)
st.caption(f"Tema: GitHub Dark · cor de destaque {CORES['azul']}")
