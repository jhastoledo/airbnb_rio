"""Página: simulador do preço da diária de um anúncio novo."""

import plotly.graph_objects as go
import streamlit as st
from style import CORES, PALETTE, layout_plotly

from src.simulador import TIPOS_DE_QUARTO, contribuicoes, montar_anuncio
from utils import (
    carregar_modelos,
    carregar_referencias,
    faixa_tipica,
    perfil_do_anuncio,
    preco_por_perfil,
    reais,
)

AMENIDADES = {
    "Piscina": "amen_pool",
    "Estacionamento gratuito no local": "amen_free_parking_on_premises",
    "Ar-condicionado": "amen_air_conditioning",
    "Vista para a praia": "amen_beach_view",
    "Acesso à praia": "amen_beach_access",
    "Varanda": "amen_patio_or_balcony",
    "Academia": "amen_gym",
    "Wi-Fi": "amen_wifi",
    "Cozinha": "amen_kitchen",
    "Máquina de lavar": "amen_washer",
    "Espaço de trabalho": "amen_dedicated_workspace",
    "Porteiro": "amen_doorman",
}

NOMES_VARIAVEIS = {
    "bedrooms": "Quartos",
    "accommodates": "Hóspedes",
    "banheiros": "Banheiros",
    "beds": "Camas",
    "dist_orla_km": "Distância da orla",
    "latitude": "Posição (latitude)",
    "longitude": "Posição (longitude)",
    "neighbourhood_cleansed": "Bairro",
    "room_type": "Tipo de hospedagem",
    "property_type": "Tipo de imóvel",
    "minimum_nights": "Mínimo de noites",
    "superhost": "Superhost",
    "anos_como_anfitriao": "Anos como anfitrião",
    "calculated_host_listings_count": "Anúncios do anfitrião",
    "n_amenidades": "Nº de amenidades",
    "banheiro_compartilhado": "Banheiro compartilhado",
    "texto_cobertura": "Menciona cobertura",
    "texto_vista_mar": "Menciona vista para o mar",
    "texto_luxo": "Menciona luxo",
}
NOMES_AMENIDADES = {coluna: nome for nome, coluna in AMENIDADES.items()}


def nome_legivel(variavel: str) -> str:
    if variavel in NOMES_VARIAVEIS:
        return NOMES_VARIAVEIS[variavel]
    if variavel in NOMES_AMENIDADES:
        return NOMES_AMENIDADES[variavel]
    return variavel.removeprefix("amen_").replace("_", " ").capitalize()


modelo, _ = carregar_modelos()
colunas, referencia, bairros, imoveis = carregar_referencias()

st.markdown(
    "<span class='kicker'>Airbnb Rio · Simulador</span>", unsafe_allow_html=True
)
st.title("Quanto vale uma diária no Rio?")
st.markdown(
    "Descreva o imóvel e veja quanto anúncios parecidos costumam cobrar por noite. "
    "O modelo foi treinado com 43.847 anúncios do Rio de Janeiro e usa só o que "
    "existe no cadastro, como num anúncio recém-criado."
)

entrada, resultado = st.columns([1.05, 1], gap="large")

with entrada:
    st.subheader("Localização")
    lista_bairros = list(bairros.index)
    bairro = st.selectbox(
        "Bairro", lista_bairros, index=lista_bairros.index("Copacabana")
    )
    distancia = st.slider(
        "Distância até a praia (km)",
        0.0,
        20.0,
        float(round(bairros.loc[bairro, "dist_orla_km"], 1)),
        0.1,
        format="%.1f km",
        key=f"distancia_{bairro}",
        help="Começa na distância mediana dos anúncios do bairro.",
    )

    st.subheader("Imóvel")
    tipo = st.radio("Tipo de hospedagem", list(TIPOS_DE_QUARTO), horizontal=True)
    c1, c2 = st.columns(2)
    hospedes = c1.slider("Hóspedes", 1, 16, 4)
    quartos = c2.number_input("Quartos", 0, 10, 1)
    camas = c1.number_input("Camas", 1, 20, max(1, int(quartos)))
    banheiros = c2.number_input("Banheiros", 0.0, 10.0, 1.0, 0.5, format="%.1f")
    compartilhado = st.checkbox(
        "Banheiro compartilhado", value=tipo == "Quarto compartilhado"
    )

    st.subheader("Estrutura")
    escolhidas = st.multiselect(
        "Amenidades",
        list(AMENIDADES),
        default=[nome for nome, coluna in AMENIDADES.items() if referencia[coluna]],
    )
    n_amenidades = st.slider(
        "Total de amenidades no anúncio",
        0,
        80,
        int(referencia["n_amenidades"]),
        help="Contando todas, não só as da lista acima. A mediana do Rio é 26.",
    )

    with st.expander("Regras, anfitrião e texto do anúncio"):
        minimo_noites = st.number_input("Mínimo de noites", 1, 365, 2)
        superhost = st.toggle("Sou superhost")
        anos = st.slider(
            "Anos como anfitrião",
            0,
            15,
            round(referencia["anos_como_anfitriao"]),
            help="A mediana dos anfitriões do Rio é de 4 anos.",
        )
        anuncios = st.number_input("Quantos anúncios você tem", 1, 500, 1)
        st.caption("O título ou a descrição mencionam:")
        cobertura = st.checkbox("cobertura")
        vista_mar = st.checkbox("vista para o mar")
        luxo = st.checkbox("luxo")

entradas = {
    "neighbourhood_cleansed": bairro,
    "dist_orla_km": distancia,
    "room_type": TIPOS_DE_QUARTO[tipo],
    "accommodates": hospedes,
    "bedrooms": quartos,
    "beds": camas,
    "banheiros": banheiros,
    "banheiro_compartilhado": compartilhado,
    "minimum_nights": minimo_noites,
    "superhost": superhost,
    "anos_como_anfitriao": anos,
    "calculated_host_listings_count": anuncios,
    "n_amenidades": n_amenidades,
    "texto_cobertura": cobertura,
    "texto_vista_mar": vista_mar,
    "texto_luxo": luxo,
    **{coluna: nome in escolhidas for nome, coluna in AMENIDADES.items()},
}
anuncio = montar_anuncio(entradas, referencia, bairros, imoveis)

preco = float(modelo.predict(anuncio)[0])
q1, q3 = faixa_tipica()
numero_perfil, nome_perfil = perfil_do_anuncio(anuncio)
mediana_perfil = preco_por_perfil()[nome_perfil]
base, efeitos = contribuicoes(modelo, anuncio, colunas)

with resultado:
    st.markdown(
        f"""
        <div class='preco'>
          <span class='kicker'>Diária estimada</span>
          <div><span class='preco-valor'>{reais(preco)}</span>
          <span class='preco-noite'>por noite</span></div>
          <div class='preco-faixa'>Metade dos anúncios parecidos cobra entre
          <b>{reais(preco * q1)}</b> e <b>{reais(preco * q3)}</b>.</div>
        </div>
        <div class='perfil' style='--cor:{PALETTE[numero_perfil]}'>
          <span class='perfil-nome'>Perfil: {nome_perfil}</span><br>
          <span class='perfil-texto'>A diária mediana deste perfil no Rio é de
          {reais(mediana_perfil)}.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("O que formou este preço")
    st.caption(
        f"Partindo da diária média do modelo ({reais(base)}), quanto cada "
        "característica multiplica a previsão."
    )
    principais = efeitos.head(8).iloc[::-1]
    fig = go.Figure(
        go.Bar(
            x=principais.values * 100,
            y=[nome_legivel(v) for v in principais.index],
            orientation="h",
            marker_color=[
                CORES["vermelho"] if v > 0 else CORES["azul"] for v in principais.values
            ],
            text=[f"{v:+.0%}" for v in principais.values],
            textposition="outside",
            cliponaxis=False,
        )
    )
    limite = max(abs(principais.values).max() * 100 * 1.35, 5)
    fig.update_xaxes(ticksuffix="%", title=None, range=[-limite, limite])
    st.plotly_chart(layout_plotly(fig, height=360), width="stretch")
    st.markdown(
        "<p class='nota'>Vermelho encarece e azul barateia. Os efeitos se multiplicam: "
        "+20% e −10% juntos dão +8%, não +10%. Os efeitos de latitude e longitude "
        "vêm da posição mediana do bairro.</p>",
        unsafe_allow_html=True,
    )
