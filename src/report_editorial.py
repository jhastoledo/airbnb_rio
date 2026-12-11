"""Relatório HTML no estilo editorial (reportagem de dados), tema escuro.

Uma página única e autocontida: as figuras entram como base64, e só as
fontes vêm do Google Fonts (sem internet, o navegador usa as fontes do
sistema). O fundo é o mesmo das figuras do projeto (#0d1117), para elas se
fundirem com a página.

Os textos aceitam um markdown mínimo: **negrito**, *itálico* e `código`.

Uso:
    rel = RelatorioEditorial(
        "Quanto vale uma diária no Rio?",
        subtitulo="...",
        autor_foto="reports/assets/autor.jpeg",
    )
    rel.set_capa_numeros([("26,9%", "erro típico no teste")])
    rel.add_secao("O problema", kicker="Contexto")
    rel.add_paragrafos("Primeiro parágrafo.", "Segundo parágrafo.")
    rel.add_figura("reports/figures/36.png", "Real x previsto", "Legenda.")
    rel.salvar("reports/relatorio_final.html")
"""

import base64
import html
import re
import unicodedata
from datetime import date
from pathlib import Path

import pandas as pd

CORES_EDITORIAL = {
    "fundo": "#0d1117",
    "surf": "#161b22",
    "surf2": "#1c2330",
    "borda": "#30363d",
    "texto": "#e6edf3",
    "texto2": "#9da7b3",
    "areia": "#e3b341",
    "sol": "#ffa657",
    "mar": "#58a6ff",
    "verde": "#3fb950",
    "roxo": "#d2a8ff",
    "vermelho": "#ff7b72",
}

AUTOR_PADRAO = {
    "nome": "Jhonnes Toledo",
    "titulo": "Físico e cientista de dados",
    "github": "https://github.com/jhastoledo",
    "linkedin": "https://www.linkedin.com/in/jhastoledo/",
    "site": "https://jhonnestoledo.com.br/",
}

PALAVRAS_POR_MINUTO = 200


def _md(texto: str) -> str:
    """Converte o markdown mínimo (**negrito**, *itálico*, `código`) em HTML."""
    texto = re.sub(r"`([^`]+)`", r"<code>\1</code>", texto)
    texto = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", texto)
    return re.sub(r"(?<![*\w])\*([^*]+)\*(?![*\w])", r"<em>\1</em>", texto)


def _slug(texto: str) -> str:
    """'Quão bem ele prevê?' -> 'quao-bem-ele-preve'."""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore")
    return re.sub(r"[^a-z0-9]+", "-", sem_acento.decode().lower()).strip("-")


def _palavras(html_texto: str) -> int:
    return len(re.sub(r"<[^>]+>", " ", html_texto).split())


def _imagem_base64(caminho: Path) -> str:
    mime = "jpeg" if caminho.suffix.lower() in (".jpg", ".jpeg") else "png"
    dados = base64.b64encode(caminho.read_bytes()).decode("utf-8")
    return f"data:image/{mime};base64,{dados}"


class RelatorioEditorial:
    """Relatório de página única no formato de reportagem de dados."""

    def __init__(
        self,
        titulo: str,
        subtitulo: str = "",
        kicker: str = "",
        repo_url: str = "",
        app_url: str = "",
        fonte_dados: str = "",
        data_publicacao: date | None = None,
        autor_foto=None,
    ):
        self.titulo = titulo
        self.subtitulo = subtitulo
        self.kicker = kicker
        self.repo_url = repo_url.rstrip("/")
        self.app_url = app_url
        self.fonte_dados = fonte_dados
        self.data_publicacao = data_publicacao or date.today()
        self.autor = dict(AUTOR_PADRAO)
        self._foto = ""
        if autor_foto:
            self.set_autor_foto(autor_foto)
        self._capa_numeros: list[tuple[str, str]] = []
        self._intro: list[str] = []
        self._secoes: list[dict] = []
        self._n_figuras = 0
        self._palavras = 0

    # ── Configuração ─────────────────────────────────────────────

    def set_autor(self, **campos) -> "RelatorioEditorial":
        """Troca nome, titulo, github, linkedin ou site do autor."""
        self.autor.update({k: v for k, v in campos.items() if v is not None})
        return self

    def set_autor_foto(self, caminho) -> "RelatorioEditorial":
        """Foto do autor (jpeg ou png), embutida em base64 na capa e no rodapé."""
        caminho = Path(caminho)
        if not caminho.exists():
            raise FileNotFoundError(f"Foto não encontrada: {caminho}")
        self._foto = _imagem_base64(caminho)
        return self

    def set_capa_numeros(self, numeros: list[tuple[str, str]]) -> "RelatorioEditorial":
        """Os números de destaque da capa: lista de (valor, rótulo)."""
        self._capa_numeros = list(numeros)
        return self

    # ── Estrutura ────────────────────────────────────────────────

    def add_secao(self, titulo: str, kicker: str = "") -> "RelatorioEditorial":
        """Abre uma seção numerada; os blocos seguintes entram nela."""
        self._secoes.append(
            {"id": _slug(titulo), "titulo": titulo, "kicker": kicker, "blocos": []}
        )
        return self

    def _adicionar(self, bloco: str) -> "RelatorioEditorial":
        destino = self._secoes[-1]["blocos"] if self._secoes else self._intro
        destino.append(bloco)
        return self

    # ── Blocos de conteúdo ───────────────────────────────────────

    def add_paragrafos(self, *textos: str) -> "RelatorioEditorial":
        """Um ou mais parágrafos de texto corrido."""
        for texto in textos:
            conteudo = _md(texto)
            self._palavras += _palavras(conteudo)
            self._adicionar(f"<p class='texto rev'>{conteudo}</p>")
        return self

    def add_lista(self, itens: list[str]) -> "RelatorioEditorial":
        """Lista com marcadores."""
        lis = "".join(f"<li>{_md(item)}</li>" for item in itens)
        self._palavras += _palavras(lis)
        return self._adicionar(f"<ul class='lista rev'>{lis}</ul>")

    def add_citacao(self, texto: str, fonte: str = "") -> "RelatorioEditorial":
        """Frase de destaque em letra grande (pull quote)."""
        rodape = f"<cite>{html.escape(fonte)}</cite>" if fonte else ""
        return self._adicionar(
            f"<blockquote class='citacao rev'><p>{_md(texto)}</p>{rodape}</blockquote>"
        )

    def add_numeros(self, numeros: list[tuple[str, str]]) -> "RelatorioEditorial":
        """Faixa de números grandes: lista de (valor, rótulo)."""
        itens = "".join(
            f"<div class='numero'><span class='numero-valor'>{valor}</span>"
            f"<span class='numero-rotulo'>{_md(rotulo)}</span></div>"
            for valor, rotulo in numeros
        )
        return self._adicionar(f"<div class='numeros rev'>{itens}</div>")

    def add_nota(
        self, texto: str, titulo: str = "", tipo: str = "insight"
    ) -> "RelatorioEditorial":
        """Caixa lateral. tipo: 'insight' (areia), 'metodo' (mar) ou 'alerta' (sol)."""
        cabeca = (
            f"<span class='nota-titulo'>{html.escape(titulo)}</span>" if titulo else ""
        )
        self._palavras += _palavras(texto)
        return self._adicionar(
            f"<aside class='nota nota-{tipo} rev'>{cabeca}<p>{_md(texto)}</p></aside>"
        )

    def add_figura(
        self, caminho, titulo: str, legenda: str = "", larga: bool = True
    ) -> "RelatorioEditorial":
        """Figura numerada, embutida em base64. larga=True passa da coluna de texto."""
        caminho = Path(caminho)
        if not caminho.exists():
            raise FileNotFoundError(f"Figura não encontrada: {caminho}")
        self._n_figuras += 1
        classe = "figura larga" if larga else "figura"
        texto_legenda = f" {_md(legenda)}" if legenda else ""
        return self._adicionar(
            f"<figure class='{classe} rev'>"
            f"<img src='{_imagem_base64(caminho)}' alt='{html.escape(titulo)}' "
            f"loading='lazy'>"
            f"<figcaption><span class='fig-n'>Figura {self._n_figuras}</span>"
            f"<strong>{html.escape(titulo)}.</strong>{texto_legenda}</figcaption>"
            f"</figure>"
        )

    def add_tabela(
        self,
        df: pd.DataFrame,
        titulo: str = "",
        destaque=None,
        formatos: dict | None = None,
    ) -> "RelatorioEditorial":
        """Tabela enxuta. destaque: rótulo do índice da linha a realçar.

        formatos: {coluna: função ou string de formato}, por exemplo
        {"RMSLE": "{:.3f}", "MAE": lambda v: f"R$ {v:,.0f}"}.
        """
        formatos = formatos or {}

        def formatar(coluna, valor):
            regra = formatos.get(coluna)
            if regra is None or pd.isna(valor):
                return html.escape(str(valor))
            return regra(valor) if callable(regra) else regra.format(valor)

        numericas = set(df.select_dtypes("number").columns)
        cabecalho = "".join(
            f"<th class='{'num' if c in numericas else ''}'>{html.escape(str(c))}</th>"
            for c in df.columns
        )
        linhas = []
        for rotulo, linha in df.iterrows():
            classe = " class='destaque'" if rotulo == destaque else ""
            celulas = "".join(
                f"<td class='{'num' if c in numericas else ''}'>{formatar(c, linha[c])}</td>"
                for c in df.columns
            )
            linhas.append(
                f"<tr{classe}><th>{html.escape(str(rotulo))}</th>{celulas}</tr>"
            )
        legenda = f"<caption>{html.escape(titulo)}</caption>" if titulo else ""
        return self._adicionar(
            f"<div class='tabela rev'><table>{legenda}<thead><tr><th></th>{cabecalho}"
            f"</tr></thead><tbody>{''.join(linhas)}</tbody></table></div>"
        )

    def add_cartoes(self, cartoes: list[dict]) -> "RelatorioEditorial":
        """Grade de cartões: dicts com titulo, valor, texto e cor (opcional)."""
        itens = "".join(
            f"<div class='cartao' style='--cor:{c.get('cor', CORES_EDITORIAL['areia'])}'>"
            f"<span class='cartao-valor'>{c.get('valor', '')}</span>"
            f"<span class='cartao-titulo'>{html.escape(c['titulo'])}</span>"
            f"<span class='cartao-texto'>{_md(c.get('texto', ''))}</span></div>"
            for c in cartoes
        )
        return self._adicionar(f"<div class='cartoes rev'>{itens}</div>")

    def add_html(self, html_livre: str) -> "RelatorioEditorial":
        """HTML livre, para o que os outros blocos não cobrem."""
        return self._adicionar(html_livre)

    # ── Renderização ─────────────────────────────────────────────

    def minutos_de_leitura(self) -> int:
        return max(1, round(self._palavras / PALAVRAS_POR_MINUTO))

    def _avatar(self, classe: str = "avatar") -> str:
        """Foto do autor, ou as iniciais quando não há foto."""
        nome = html.escape(self.autor["nome"])
        if self._foto:
            return (
                f"<span class='{classe}'><img src='{self._foto}' alt='{nome}'></span>"
            )
        if classe != "avatar":
            return ""
        iniciais = "".join(p[0] for p in self.autor["nome"].split()[:2]).upper()
        return f"<span class='{classe}'>{iniciais}</span>"

    def _capa(self) -> str:
        numeros = "".join(
            f"<div class='capa-numero'><span class='capa-valor'>{valor}</span>"
            f"<span class='capa-rotulo'>{_md(rotulo)}</span></div>"
            for valor, rotulo in self._capa_numeros
        )
        kicker = (
            f"<span class='kicker'>{html.escape(self.kicker)}</span>"
            if self.kicker
            else ""
        )
        subtitulo = (
            f"<p class='dek'>{_md(self.subtitulo)}</p>" if self.subtitulo else ""
        )
        nome = html.escape(self.autor["nome"])
        if self.autor.get("site"):
            nome = f"<a href='{self.autor['site']}' target='_blank' rel='noopener'>{nome}</a>"
        botoes = ""
        if self.app_url:
            botoes += f"<a class='botao primario' href='{self.app_url}' target='_blank' rel='noopener'>Abrir o simulador</a>"
        if self.repo_url:
            botoes += f"<a class='botao' href='{self.repo_url}' target='_blank' rel='noopener'>Código no GitHub</a>"
        return (
            "<header class='capa'><div class='capa-brilho'></div>"
            "<svg class='capa-ondas' viewBox='0 0 1440 120' preserveAspectRatio='none' aria-hidden='true'>"
            "<path d='M0 70 C240 30 480 110 720 70 S1200 30 1440 70 V120 H0 Z'/>"
            "<path d='M0 90 C240 60 480 120 720 90 S1200 60 1440 90 V120 H0 Z'/></svg>"
            f"<div class='capa-conteudo'>{kicker}<h1>{html.escape(self.titulo)}</h1>{subtitulo}"
            f"<div class='byline'><span class='byline-autor'>{self._avatar('avatar-mini')}Por <strong>{nome}</strong></span>"
            f"<span>{self.data_publicacao:%d/%m/%Y}</span>"
            f"<span>{self.minutos_de_leitura()} min de leitura</span></div>"
            f"<div class='capa-botoes'>{botoes}</div>"
            f"<div class='capa-numeros'>{numeros}</div></div></header>"
        )

    def _sumario(self) -> str:
        itens = "".join(
            f"<li><a href='#{s['id']}'><span class='sum-n'>{i:02d}</span>{html.escape(s['titulo'])}</a></li>"
            for i, s in enumerate(self._secoes, start=1)
        )
        return f"<nav class='sumario rev'><span class='sumario-titulo'>Neste relatório</span><ol>{itens}</ol></nav>"

    def _corpo(self) -> str:
        partes = (
            [f"<div class='intro'>{''.join(self._intro)}</div>"] if self._intro else []
        )
        if len(self._secoes) >= 3:
            partes.append(self._sumario())
        for i, s in enumerate(self._secoes, start=1):
            kicker = (
                f"<span class='secao-kicker'>{html.escape(s['kicker'])}</span>"
                if s["kicker"]
                else ""
            )
            partes.append(
                f"<section id='{s['id']}' class='secao'>"
                f"<div class='secao-cabeca rev'><span class='secao-n'>{i:02d}</span>{kicker}"
                f"<h2>{html.escape(s['titulo'])}</h2></div>{''.join(s['blocos'])}</section>"
            )
        return "".join(partes)

    def _rodape(self) -> str:
        a = self.autor
        links = [
            f"<a href='{url}' target='_blank' rel='noopener'>{rotulo}</a>"
            for rotulo, url in [
                ("Site", a.get("site")),
                ("GitHub", a.get("github")),
                ("LinkedIn", a.get("linkedin")),
                ("Repositório", self.repo_url),
                ("Simulador", self.app_url),
            ]
            if url
        ]
        fonte = (
            f"<p class='fonte'>{_md(self.fonte_dados)}</p>" if self.fonte_dados else ""
        )
        return (
            "<footer class='rodape'><div class='rodape-autor'>"
            f"{self._avatar()}<div><span class='autor-nome'>"
            f"{html.escape(a['nome'])}</span><span class='autor-titulo'>"
            f"{html.escape(a['titulo'])}</span></div></div>"
            f"<div class='rodape-links'>{''.join(links)}</div>{fonte}</footer>"
            "<button id='topo' aria-label='Voltar ao topo'>↑</button>"
        )

    def render(self) -> str:
        fontes = (
            "<link rel='preconnect' href='https://fonts.googleapis.com'>"
            "<link rel='preconnect' href='https://fonts.gstatic.com' crossorigin>"
            "<link rel='stylesheet' href='https://fonts.googleapis.com/css2?"
            "family=Fraunces:ital,opsz,wght@0,9..144,400..800;1,9..144,400..600"
            "&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;600&display=swap'>"
        )
        return (
            "<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{html.escape(self.titulo)}</title>{fontes}<style>{_CSS}</style></head>"
            f"<body><div id='progresso'></div>{self._capa()}<main>{self._corpo()}</main>"
            f"{self._rodape()}<script>{_JS}</script></body></html>"
        )

    def salvar(self, caminho) -> Path:
        caminho = Path(caminho)
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(self.render(), encoding="utf-8")
        return caminho


_C = CORES_EDITORIAL

_CSS = f"""
:root {{
  --fundo:{_C["fundo"]}; --surf:{_C["surf"]}; --surf2:{_C["surf2"]}; --borda:{_C["borda"]};
  --texto:{_C["texto"]}; --texto2:{_C["texto2"]}; --areia:{_C["areia"]}; --sol:{_C["sol"]};
  --mar:{_C["mar"]}; --roxo:{_C["roxo"]};
  --serif:'Fraunces',Georgia,'Times New Roman',serif;
  --sans:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif;
  --mono:'JetBrains Mono',ui-monospace,Consolas,monospace;
  --coluna:680px; --larga:1040px;
}}
*,*::before,*::after {{ box-sizing:border-box; }}
html {{ scroll-behavior:smooth; }}
body {{ margin:0; background:var(--fundo); color:var(--texto); font-family:var(--sans);
  font-size:18px; line-height:1.7; -webkit-font-smoothing:antialiased; }}
a {{ color:var(--mar); text-decoration:none; }}
a:hover {{ text-decoration:underline; }}
code {{ font-family:var(--mono); font-size:.85em; background:var(--surf2);
  border:1px solid var(--borda); border-radius:4px; padding:.1em .35em; }}
strong {{ color:#fff; font-weight:600; }}
#progresso {{ position:fixed; top:0; left:0; height:3px; width:0;
  background:linear-gradient(90deg,var(--areia),var(--sol)); z-index:20; }}

/* ── Capa ─────────────────────────────────────────── */
.capa {{ position:relative; overflow:hidden; min-height:92vh; display:flex; align-items:center;
  padding:96px 24px 140px; border-bottom:1px solid var(--borda); }}
.capa-brilho {{ position:absolute; inset:0; pointer-events:none;
  background:
    radial-gradient(ellipse 60% 45% at 78% 18%, rgba(255,166,87,.22), transparent 70%),
    radial-gradient(ellipse 50% 40% at 12% 85%, rgba(88,166,255,.16), transparent 70%),
    radial-gradient(ellipse 35% 30% at 55% 60%, rgba(210,168,255,.08), transparent 70%); }}
.capa-ondas {{ position:absolute; left:0; right:0; bottom:0; width:100%; height:120px; }}
.capa-ondas path:first-child {{ fill:rgba(88,166,255,.06); }}
.capa-ondas path:last-child {{ fill:rgba(88,166,255,.10); }}
.capa-conteudo {{ position:relative; max-width:var(--larga); margin:0 auto; width:100%; }}
.kicker {{ font-family:var(--mono); font-size:.78rem; letter-spacing:.18em; text-transform:uppercase;
  color:var(--areia); }}
.capa h1 {{ font-family:var(--serif); font-weight:700; font-size:clamp(2.8rem,7vw,5.6rem);
  line-height:1.02; letter-spacing:-.02em; margin:.35em 0 .3em; max-width:14ch;
  background:linear-gradient(180deg,#fff 30%,#c9d4e0); -webkit-background-clip:text;
  background-clip:text; color:transparent; }}
.dek {{ font-family:var(--serif); font-size:clamp(1.2rem,2.2vw,1.55rem); line-height:1.45;
  color:var(--texto2); max-width:36em; margin:0 0 1.6em; font-weight:400; }}
.byline {{ display:flex; flex-wrap:wrap; gap:.4em 1.4em; font-size:.88rem; color:var(--texto2); }}
.byline-autor {{ display:inline-flex; align-items:center; gap:.6em; }}
.avatar-mini {{ width:30px; height:30px; border-radius:50%; overflow:hidden;
  border:1px solid var(--areia); display:inline-block; }}
.avatar-mini img {{ width:100%; height:100%; object-fit:cover; display:block; }}
.byline a {{ color:#fff; border-bottom:1px solid var(--areia); }}
.byline a:hover {{ color:var(--areia); text-decoration:none; }}
.byline span + span::before {{ content:'·'; margin-right:1.4em; color:var(--borda); }}
.capa-botoes {{ display:flex; flex-wrap:wrap; gap:12px; margin:1.8em 0 0; }}
.botao {{ font-size:.9rem; font-weight:500; padding:.65em 1.2em; border-radius:999px;
  border:1px solid var(--borda); color:var(--texto); background:rgba(22,27,34,.6);
  transition:border-color .2s, transform .2s; }}
.botao:hover {{ border-color:var(--areia); text-decoration:none; transform:translateY(-1px); }}
.botao.primario {{ background:var(--areia); border-color:var(--areia); color:#1a1405; }}
.capa-numeros {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr));
  gap:0; margin-top:3.2em; border-top:1px solid var(--borda); }}
.capa-numero {{ padding:1.3em 1.2em 0 0; }}
.capa-numero + .capa-numero {{ padding-left:1.2em; border-left:1px solid var(--borda); }}
.capa-valor {{ display:block; font-family:var(--serif); font-size:clamp(2.2rem,4vw,3.1rem);
  font-weight:600; line-height:1; color:var(--areia); font-variant-numeric:tabular-nums; }}
.capa-rotulo {{ display:block; margin-top:.5em; font-size:.88rem; line-height:1.45; color:var(--texto2); }}

/* ── Corpo ────────────────────────────────────────── */
main {{ padding:40px 24px 80px; }}
.intro, .secao > *:not(.larga) {{ max-width:var(--coluna); margin-left:auto; margin-right:auto; }}
.texto {{ margin:0 auto 1.25em; }}
.intro .texto:first-child::first-letter {{ font-family:var(--serif); float:left; font-size:3.6em;
  line-height:.85; padding:.06em .1em 0 0; color:var(--areia); font-weight:700; }}
.sumario {{ max-width:var(--coluna); margin:56px auto 24px; padding:28px 0;
  border-top:1px solid var(--borda); border-bottom:1px solid var(--borda); }}
.sumario-titulo, .secao-kicker, .fig-n {{ font-family:var(--mono); font-size:.74rem;
  letter-spacing:.16em; text-transform:uppercase; color:var(--areia); }}
.sumario ol {{ list-style:none; margin:14px 0 0; padding:0; columns:2; column-gap:32px; }}
.sumario li {{ break-inside:avoid; margin:0 0 6px; }}
.sumario a {{ color:var(--texto); font-size:.95rem; }}
.sum-n {{ font-family:var(--mono); color:var(--texto2); margin-right:.8em; font-size:.85em; }}
.secao {{ padding-top:72px; }}
.secao-cabeca {{ position:relative; margin-bottom:1.6em !important; }}
.secao-n {{ display:block; font-family:var(--serif); font-size:4.5rem; font-weight:400; line-height:1;
  color:rgba(227,179,65,.12); -webkit-text-stroke:1.5px rgba(227,179,65,.85); margin-bottom:.15em; }}
.secao h2 {{ font-family:var(--serif); font-size:clamp(1.9rem,3.4vw,2.6rem); line-height:1.12;
  letter-spacing:-.01em; font-weight:650; margin:.25em 0 0; }}
.lista {{ padding-left:1.1em; margin:0 auto 1.4em; }}
.lista li {{ margin-bottom:.55em; }}
.lista li::marker {{ color:var(--areia); }}

.citacao {{ margin:2.4em auto !important; padding:0 0 0 1.4em; border-left:3px solid var(--areia); }}
.citacao p {{ font-family:var(--serif); font-style:italic; font-size:clamp(1.45rem,2.6vw,1.9rem);
  line-height:1.35; margin:0; color:#fff; }}
.citacao cite {{ display:block; margin-top:.8em; font-style:normal; font-size:.85rem; color:var(--texto2); }}

.numeros {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:16px;
  margin:2em auto !important; }}
.numero {{ background:var(--surf); border:1px solid var(--borda); border-radius:14px; padding:18px 18px 16px; }}
.numero-valor {{ display:block; font-family:var(--serif); font-size:2.2rem; font-weight:600; line-height:1.05;
  color:var(--areia); font-variant-numeric:tabular-nums; }}
.numero-rotulo {{ display:block; margin-top:.45em; font-size:.85rem; line-height:1.4; color:var(--texto2); }}

.nota {{ margin:2em auto !important; padding:20px 24px; border-radius:14px; background:var(--surf);
  border:1px solid var(--borda); border-top:3px solid var(--areia); }}
.nota-metodo {{ border-top-color:var(--mar); }}
.nota-alerta {{ border-top-color:var(--sol); }}
.nota-titulo {{ display:block; font-weight:600; margin-bottom:.35em; color:#fff; }}
.nota p {{ margin:0; font-size:.95rem; color:var(--texto2); }}

.figura {{ margin:2.6em auto !important; }}
.figura.larga {{ max-width:var(--larga); margin-left:auto; margin-right:auto; }}
.figura img {{ display:block; width:100%; height:auto; border-radius:12px; border:1px solid var(--borda); }}
.figura figcaption {{ max-width:var(--coluna); margin:14px auto 0; font-size:.88rem; line-height:1.55;
  color:var(--texto2); }}
.fig-n {{ margin-right:.8em; }}
.figura figcaption strong {{ color:var(--texto); font-weight:600; }}

.tabela {{ overflow-x:auto; margin:2em auto !important; }}
.tabela table {{ width:100%; border-collapse:collapse; font-size:.92rem; }}
.tabela caption {{ text-align:left; font-family:var(--mono); font-size:.74rem; letter-spacing:.14em;
  text-transform:uppercase; color:var(--areia); padding-bottom:10px; }}
.tabela th, .tabela td {{ padding:10px 12px; text-align:left; border-bottom:1px solid var(--borda); }}
.tabela thead th {{ font-weight:500; color:var(--texto2); font-size:.8rem; border-bottom-color:var(--texto2); }}
.tabela tbody th {{ font-weight:500; }}
.tabela .num {{ text-align:right; font-family:var(--mono); font-variant-numeric:tabular-nums; }}
.tabela tr.destaque {{ background:linear-gradient(90deg,rgba(227,179,65,.12),rgba(227,179,65,.02)); }}
.tabela tr.destaque th, .tabela tr.destaque td {{ color:#fff; font-weight:600; }}

.cartoes {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:14px;
  margin:2em auto !important; max-width:var(--larga) !important; }}
.cartao {{ position:relative; background:var(--surf); border:1px solid var(--borda); border-radius:14px;
  padding:20px 18px 18px; overflow:hidden; }}
.cartao::before {{ content:''; position:absolute; left:0; right:0; top:0; height:3px; background:var(--cor); }}
.cartao-valor {{ display:block; font-family:var(--serif); font-size:1.9rem; font-weight:600; color:var(--cor); line-height:1.1; }}
.cartao-titulo {{ display:block; margin:.45em 0 .3em; font-weight:600; color:#fff; line-height:1.3; }}
.cartao-texto {{ display:block; font-size:.86rem; line-height:1.5; color:var(--texto2); }}

/* ── Rodapé ───────────────────────────────────────── */
.rodape {{ max-width:var(--larga); margin:0 auto; padding:48px 24px 64px; border-top:1px solid var(--borda);
  display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:24px; }}
.rodape-autor {{ display:flex; align-items:center; gap:14px; }}
.avatar {{ width:52px; height:52px; border-radius:50%; display:grid; place-items:center;
  font-family:var(--serif); font-weight:700; color:#1a1405;
  background:linear-gradient(135deg,var(--areia),var(--sol)); overflow:hidden; flex-shrink:0; }}
.avatar img {{ width:100%; height:100%; object-fit:cover; display:block; }}
.rodape .avatar:has(img) {{ width:64px; height:64px; padding:2px; }}
.rodape .avatar img {{ border-radius:50%; }}
.autor-nome {{ display:block; font-weight:600; }}
.autor-titulo {{ display:block; font-size:.85rem; color:var(--texto2); }}
.rodape-links {{ display:flex; flex-wrap:wrap; gap:18px; font-size:.92rem; }}
.fonte {{ flex-basis:100%; margin:0; font-size:.8rem; color:var(--texto2); }}
#topo {{ position:fixed; right:22px; bottom:22px; width:44px; height:44px; border-radius:50%;
  border:1px solid var(--borda); background:var(--surf); color:var(--texto); font-size:1.1rem;
  cursor:pointer; opacity:0; pointer-events:none; transition:opacity .3s; }}
#topo.visivel {{ opacity:1; pointer-events:auto; }}

/* ── Movimento e responsividade ───────────────────── */
.rev {{ opacity:0; transform:translateY(18px); transition:opacity .7s ease, transform .7s ease; }}
.rev.visivel {{ opacity:1; transform:none; }}
@media (prefers-reduced-motion:reduce) {{ .rev {{ opacity:1; transform:none; transition:none; }} }}
@media (max-width:640px) {{
  body {{ font-size:17px; }}
  .sumario ol {{ columns:1; }}
  .capa-numero + .capa-numero {{ padding-left:0; border-left:0; }}
}}
@media print {{
  .rev {{ opacity:1; transform:none; }}
  #progresso, #topo, .capa-botoes {{ display:none; }}
  .capa {{ min-height:auto; }}
  .figura, .tabela, .nota, .cartoes {{ break-inside:avoid; }}
}}
"""

_JS = """
const barra = document.getElementById('progresso');
const topo = document.getElementById('topo');
addEventListener('scroll', () => {
  const total = document.documentElement.scrollHeight - innerHeight;
  barra.style.width = (total > 0 ? scrollY / total * 100 : 0) + '%';
  topo.classList.toggle('visivel', scrollY > innerHeight);
}, {passive: true});
topo.addEventListener('click', () => scrollTo({top: 0, behavior: 'smooth'}));
const observador = new IntersectionObserver((entradas) => {
  entradas.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('visivel'); observador.unobserve(e.target); } });
}, {rootMargin: '0px 0px -8% 0px'});
document.querySelectorAll('.rev').forEach((el) => observador.observe(el));
"""
