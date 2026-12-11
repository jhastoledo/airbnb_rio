"""
style.py — Tema visual do app Streamlit (GitHub Dark com destaque em areia).

Espelha as cores do src/viz_config (notebooks) e do relatório editorial, para
o app, as figuras e o relatório parecerem uma peça só.

Uso no main.py:
    from style import aplicar_estilo
    aplicar_estilo()

Uso nas páginas:
    from style import CORES, PALETTE, layout_plotly
"""

import streamlit as st

CORES = {
    "fundo": "#0d1117",
    "surf": "#161b22",
    "borda": "#30363d",
    "texto": "#e6edf3",
    "texto2": "#9da7b3",
    "azul": "#58a6ff",
    "verde": "#3fb950",
    "roxo": "#d2a8ff",
    "laranja": "#ffa657",
    "vermelho": "#ff7b72",
    "amarelo": "#e3b341",
}

# Paleta por categoria/cluster (mesma ordem dos notebooks)
PALETTE = ["#58a6ff", "#ff7b72", "#3fb950", "#d2a8ff", "#ffa657", "#79c0ff"]

FONTES = (
    "https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500..700"
    "&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;600&display=swap"
)


def aplicar_estilo():
    """Injeta o CSS global. Chamar uma vez no main.py."""
    c = CORES
    st.markdown(
        f"""
    <link rel="stylesheet" href="{FONTES}">
    <style>
      .stApp {{ background: {c["fundo"]}; color: {c["texto"]}; }}
      html, body, [class*="css"], .stMarkdown, p, label {{ font-family: 'Inter', sans-serif; }}
      h1, h2, h3 {{ font-family: 'Fraunces', Georgia, serif !important; color: #fff !important;
        letter-spacing: -.01em; }}
      [data-testid="stSidebar"] {{ background: {c["surf"]}; border-right: 1px solid {c["borda"]}; }}
      div[data-testid="stMetric"] {{ background: {c["surf"]}; border: 1px solid {c["borda"]};
        border-radius: 12px; padding: 14px 18px; }}
      [data-testid="stMetricValue"] {{ font-family: 'Fraunces', Georgia, serif; color: {c["amarelo"]}; }}
      .kicker {{ font-family: 'JetBrains Mono', monospace; font-size: .75rem; letter-spacing: .16em;
        text-transform: uppercase; color: {c["amarelo"]}; }}
      .preco {{ background: {c["surf"]}; border: 1px solid {c["borda"]}; border-top: 3px solid {c["amarelo"]};
        border-radius: 14px; padding: 22px 24px; }}
      .preco-valor {{ font-family: 'Fraunces', Georgia, serif; font-size: 3.2rem; font-weight: 700;
        line-height: 1.05; color: {c["amarelo"]}; }}
      .preco-noite {{ font-size: 1rem; color: {c["texto2"]}; margin-left: .3em; }}
      .preco-faixa {{ margin-top: .6em; color: {c["texto2"]}; font-size: .95rem; }}
      .preco-faixa b {{ color: {c["texto"]}; white-space: nowrap; }}
      .perfil {{ background: {c["surf"]}; border: 1px solid {c["borda"]}; border-left: 4px solid var(--cor);
        border-radius: 12px; padding: 14px 18px; margin-top: 14px; }}
      .perfil-nome {{ font-weight: 600; color: #fff; }}
      .perfil-texto {{ font-size: .9rem; color: {c["texto2"]}; }}
      .nota {{ font-size: .85rem; color: {c["texto2"]}; }}
    </style>
    """,
        unsafe_allow_html=True,
    )


def layout_plotly(fig, height=400):
    """Aplica o tema escuro a uma figura Plotly. Retorna a própria fig."""
    fig.update_layout(
        plot_bgcolor=CORES["surf"],
        paper_bgcolor=CORES["fundo"],
        font={"color": CORES["texto"], "family": "Inter, sans-serif"},
        height=height,
        margin={"l": 10, "r": 10, "t": 30, "b": 10},
    )
    fig.update_xaxes(gridcolor=CORES["borda"], zerolinecolor=CORES["borda"])
    fig.update_yaxes(gridcolor=CORES["borda"])
    return fig
