"""
report.py — Gerador de relatorios HTML (tema GitHub Dark) — v3

Novidades da v3:
  • Cabecalho com botoes de acao (repositorio, app publicado)
  • Rodape redesenhado, sem redundancia com o topo
  • Icones SVG inline (GitHub, LinkedIn, download, link externo)
  • Elementos decorativos: orbes de gradiente, grade de pontos
  • Barra de progresso de leitura + revelacao suave ao rolar
  • Botao "voltar ao topo"
  • Secoes numeradas

API mantida da v2 (add_secao, add_metricas, add_tabela, add_figuras,
add_destaque, add_comparacao, add_kpi, add_lista, add_tags, salvar).

Uso:
    rel = (RelatorioHTML("Titulo",
                         subtitulo="...",
                         projeto="repo_name",
                         repo_url="https://github.com/user/repo",
                         app_url="https://app.streamlit.app")
           .add_tags(["Python", "PyTorch"])
           .add_secao("Resultados", "<p>...</p>")
           .salvar(caminho))
"""

import base64
import re
import unicodedata
from datetime import datetime
from pathlib import Path

import pandas as pd

try:
    from src.viz_config import CORES
except Exception:  # pragma: no cover
    CORES = {
        "azul": "#58a6ff",
        "verde": "#3fb950",
        "roxo": "#d2a8ff",
        "laranja": "#ffa657",
        "vermelho": "#ff7b72",
        "amarelo": "#e3b341",
        "texto": "#e6edf3",
        "texto2": "#8b949e",
        "fundo": "#0d1117",
        "surf": "#161b22",
        "borda": "#30363d",
    }

AUTOR_PADRAO = {
    "nome": "Jhonnes Toledo",
    "titulo": "Fisico | Cientista de Dados",
    "github": "https://github.com/jhastoledo",
    "linkedin": "https://www.linkedin.com/in/jhastoledo/",
}

# ── Icones SVG inline (sem dependencia externa) ──────────────────
ICO = {
    "github": (
        '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 .3a12 12 0 '
        "0 0-3.8 23.4c.6.1.8-.3.8-.6v-2c-3.3.7-4-1.6-4-1.6-.6-1.4-1.4-1.8-1.4"
        "-1.8-1.1-.8.1-.8.1-.8 1.2.1 1.9 1.3 1.9 1.3 1.1 1.9 2.9 1.3 3.6 1 .1"
        "-.8.4-1.3.8-1.6-2.7-.3-5.5-1.3-5.5-5.9 0-1.3.5-2.4 1.2-3.2-.1-.3-.5-"
        "1.5.1-3.2 0 0 1-.3 3.3 1.2a11.5 11.5 0 0 1 6 0c2.3-1.5 3.3-1.2 3.3-1"
        ".2.6 1.7.2 2.9.1 3.2.8.8 1.2 1.9 1.2 3.2 0 4.6-2.8 5.6-5.5 5.9.4.4.8"
        '1.1.8 2.2v3.3c0 .3.2.7.8.6A12 12 0 0 0 12 .3"/></svg>'
    ),
    "linkedin": (
        '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M20.4 20.4h-3'
        ".6v-5.6c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9v5.7H9.4V9h3.4v1.6h.1c.5-.9"
        "1.6-1.9 3.3-1.9 3.6 0 4.2 2.4 4.2 5.4v6.3zM5.3 7.4a2.1 2.1 0 1 1 0-"
        "4.2 2.1 2.1 0 0 1 0 4.2zm1.8 13H3.5V9h3.6v11.4zM22.2 0H1.8C.8 0 0 ."
        "8 0 1.7v20.6c0 .9.8 1.7 1.8 1.7h20.4c1 0 1.8-.8 1.8-1.7V1.7c0-.9-.8"
        '-1.7-1.8-1.7z"/></svg>'
    ),
    "download": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-w'
        'idth="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2'
        '1 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 '
        '15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>'
    ),
    "externo": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-wi'
        'dth="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 '
        '13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline poi'
        'nts="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>'
    ),
    "topo": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width'
        '="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points='
        '"18 15 12 9 6 15"/></svg>'
    ),
    "insight": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-wi'
        'dth="2" stroke-linecap="round"><path d="M9 18h6M10 22h4M12 2a7 7 0 0'
        ' 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2z"/></svg>'
    ),
    "sucesso": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-wi'
        'dth="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline p'
        'oints="20 6 9 17 4 12"/></svg>'
    ),
    "alerta": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-wid'
        'th="2" stroke-linecap="round"><path d="M12 9v4M12 17h.01M10.3 3.9 1.8'
        ' 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/></'
        "svg>"
    ),
    "nota": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width'
        '="2" stroke-linecap="round"><circle cx="12" cy="12" r="10"/><path d="M1'
        '2 16v-4M12 8h.01"/></svg>'
    ),
    "erro": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width'
        '="2.5" stroke-linecap="round"><circle cx="12" cy="12" r="10"/><path d="'
        'm15 9-6 6M9 9l6 6"/></svg>'
    ),
}


def _num_ptbr(v):
    """'97,54%' -> 97.54 · '467.818' -> 467818.0. None se nao numerico."""
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace("%", "").replace("R$", "").strip()
    s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except (ValueError, TypeError):
        return None


def _slug(texto: str) -> str:
    """Titulo -> id de ancora (sem acentos, minusculo, hifens)."""
    t = re.sub(r"<[^>]+>", "", texto).strip()
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z0-9\s-]", "", t)
    return re.sub(r"\s+", "-", t).strip("-")[:50] or "secao"


def _iniciais(nome: str) -> str:
    partes = [p for p in nome.split() if p]
    if not partes:
        return "?"
    return (partes[0][0] + (partes[-1][0] if len(partes) > 1 else "")).upper()


class RelatorioHTML:
    """Relatorio HTML de pagina unica, tema GitHub Dark."""

    def __init__(
        self,
        titulo: str,
        autor: str = "",
        subtitulo: str = "",
        projeto: str = "",
        repo_url: str = "",
        app_url: str = "",
        app_label: str = "Ver aplicacao",
        autor_foto=None,
    ):
        self.titulo = titulo
        self.subtitulo = subtitulo
        self.projeto = projeto
        self.repo_url = repo_url.rstrip("/") if repo_url else ""
        self.app_url = app_url
        self.app_label = app_label
        self.autor_info = dict(AUTOR_PADRAO)
        if autor:
            self.autor_info["nome"] = autor
        self.autor_foto_b64 = None
        if autor_foto:
            self.set_autor_foto(autor_foto)
        self._blocos: list[str] = []
        self._tags: list[str] = []
        self._skills: list[str] = []
        self._secoes: list[tuple[str, str]] = []
        self._fig_n = 0
        self._tbl_n = 0
        self._resumo_html = ""

    # ── Configuracao ─────────────────────────────────────────────

    def set_autor_links(
        self, nome=None, titulo=None, github=None, linkedin=None
    ) -> "RelatorioHTML":
        for k, v in {
            "nome": nome,
            "titulo": titulo,
            "github": github,
            "linkedin": linkedin,
        }.items():
            if v is not None:
                self.autor_info[k] = v
        return self

    def set_autor_foto(self, caminho) -> "RelatorioHTML":
        """Define a foto do autor (embutida como base64 — relatorio continua
        um unico arquivo .html autocontido, mesmo padrao de add_figuras)."""
        caminho = Path(caminho)
        if caminho.exists():
            ext = caminho.suffix.lstrip(".").lower()
            mime = "jpeg" if ext in ("jpg", "jpeg") else ext
            b64 = base64.b64encode(caminho.read_bytes()).decode("utf-8")
            self.autor_foto_b64 = f"data:image/{mime};base64,{b64}"
        return self

    def add_tags(self, tags: list) -> "RelatorioHTML":
        self._tags.extend(tags)
        return self

    def add_skills(self, skills: list) -> "RelatorioHTML":
        """Badges das tecnologias/skills usadas, exibidos logo abaixo
        da descricao do projeto no cabecalho (antes das tags)."""
        self._skills.extend(skills)
        return self

    def set_resumo(
        self, texto: str, link_url: str = "", link_label: str = "Ver dataset original"
    ) -> "RelatorioHTML":
        """Pequeno resumo (1-2 frases) exibido acima do sumario, com
        link opcional para a fonte dos dados (ex.: pagina do dataset
        no Kaggle)."""
        link = (
            f"<a class='resumo-link' href='{link_url}' target='_blank' "
            f"rel='noopener'>{ICO['externo']}{link_label}</a>"
            if link_url
            else ""
        )
        self._resumo_html = f"<div class='resumo rev'><p>{texto}</p>{link}</div>"
        return self

    # ── Componentes ──────────────────────────────────────────────

    def add_secao(self, titulo: str, html_conteudo: str = "") -> "RelatorioHTML":
        if titulo:
            sid = _slug(titulo)
            n = len(self._secoes) + 1
            self._secoes.append((sid, titulo))
            self._blocos.append(
                f"<section id='{sid}' class='rev'>"
                f"<h2><span class='h2n'>{n:02d}</span>{titulo}</h2>"
                f"{html_conteudo}</section>"
            )
        else:
            self._blocos.append(f"<section class='cont rev'>{html_conteudo}</section>")
        return self

    def add_metricas(self, metricas: dict, cor: str = "verde") -> "RelatorioHTML":
        c = CORES.get(cor, CORES["verde"])
        cards = "".join(
            f"<div class='metrica'><span class='m-glow' style='background:{c}'></span>"
            f"<span class='valor' style='color:{c}'>{v}</span>"
            f"<span class='rotulo'>{rot}</span></div>"
            for rot, v in metricas.items()
        )
        self._blocos.append(f"<div class='metricas rev'>{cards}</div>")
        return self

    def add_kpi(
        self, rotulo: str, valor, delta: str = "", cor: str = "verde", nota: str = ""
    ) -> "RelatorioHTML":
        c = CORES.get(cor, CORES["verde"])
        d = (
            f"<span class='delta' style='color:{c};background:{c}1a'>{delta}</span>"
            if delta
            else ""
        )
        n = f"<div class='kpi-nota'>{nota}</div>" if nota else ""
        self._blocos.append(
            f"<div class='kpi rev' style='--acc:{c}'>"
            f"<div class='kpi-topo'><span class='kpi-rotulo'>{rotulo}</span>{d}</div>"
            f"<div class='kpi-valor' style='color:{c}'>{valor}</div>{n}</div>"
        )
        return self

    def add_card(self, html_conteudo: str) -> "RelatorioHTML":
        self._blocos.append(f"<div class='card rev'>{html_conteudo}</div>")
        return self

    def add_destaque(
        self, html_conteudo: str, tipo: str = "insight", titulo: str = ""
    ) -> "RelatorioHTML":
        mapa = {
            "insight": CORES["roxo"],
            "sucesso": CORES["verde"],
            "alerta": CORES["laranja"],
            "nota": CORES["azul"],
            "erro": CORES["vermelho"],
        }
        cor = mapa.get(tipo, CORES["roxo"])
        ico = ICO.get(tipo, ICO["insight"])
        tit = (
            f"<div class='dst-titulo' style='color:{cor}'>{titulo}</div>"
            if titulo
            else ""
        )
        self._blocos.append(
            f"<div class='destaque rev' style='--acc:{cor};"
            f"background:{cor}0f;border-color:{cor}3d'>"
            f"<div class='dst-ico' style='color:{cor};background:{cor}1f;"
            f"border-color:{cor}3d'>{ico}</div>"
            f"<div class='dst-corpo'>{tit}{html_conteudo}</div></div>"
        )
        return self

    def add_lista(self, itens: list, cor: str = "azul") -> "RelatorioHTML":
        c = CORES.get(cor, CORES["azul"])
        lis = "".join(
            f"<li><span class='marc' style='background:{c};"
            f"box-shadow:0 0 0 3px {c}26'></span>"
            f"<span class='txt'>{i}</span></li>"
            for i in itens
        )
        self._blocos.append(f"<ul class='lista rev'>{lis}</ul>")
        return self

    def _tbl_rotulo(self, titulo: str) -> str:
        self._tbl_n += 1
        return f"Tabela {self._tbl_n} — {titulo}" if titulo else f"Tabela {self._tbl_n}"

    def add_tabela(
        self,
        df: pd.DataFrame,
        titulo: str = "",
        descricao: str = "",
        incluir_indice: bool = True,
    ) -> "RelatorioHTML":
        cols = ([df.index.name or ""] if incluir_indice else []) + list(df.columns)
        cab = "".join(f"<th>{c}</th>" for c in cols)
        linhas = ""
        for idx, row in df.iterrows():
            cel = ([f"<td class='idx'>{idx}</td>"] if incluir_indice else []) + [
                f"<td>{v}</td>" for v in row
            ]
            linhas += f"<tr>{''.join(cel)}</tr>"
        rotulo = self._tbl_rotulo(titulo)
        desc = f"<div class='tbl-desc'>{descricao}</div>" if descricao else ""
        b = (
            f"<div class='tbl-card rev'><div class='tbl-titulo'>{rotulo}</div>"
            f"<div class='tbl-wrap'><table><thead><tr>{cab}</tr></thead>"
            f"<tbody>{linhas}</tbody></table></div>{desc}</div>"
        )
        self._blocos.append(b)
        return self

    def add_comparacao(
        self,
        df: pd.DataFrame,
        titulo: str = "",
        descricao: str = "",
        menor_melhor: list = None,
    ) -> "RelatorioHTML":
        """Tabela com o melhor valor de cada linha destacado."""
        menor_melhor = menor_melhor or []
        cols = [df.index.name or ""] + list(df.columns)
        cab = "".join(f"<th>{c}</th>" for c in cols)
        linhas = ""
        for idx, row in df.iterrows():
            nums = [_num_ptbr(v) for v in row]
            melhor_i = None
            if all(n is not None for n in nums) and len(nums) > 1:
                melhor_i = (
                    nums.index(min(nums))
                    if idx in menor_melhor
                    else nums.index(max(nums))
                )
            cel = [f"<td class='idx'>{idx}</td>"]
            for i, v in enumerate(row):
                cls = " class='win'" if i == melhor_i else ""
                cel.append(f"<td{cls}>{v}</td>")
            linhas += f"<tr>{''.join(cel)}</tr>"
        rotulo = self._tbl_rotulo(titulo)
        desc = f"<div class='tbl-desc'>{descricao}</div>" if descricao else ""
        b = (
            f"<div class='tbl-card rev'><div class='tbl-titulo'>{rotulo}</div>"
            f"<div class='tbl-wrap'><table class='cmp'><thead><tr>{cab}</tr>"
            f"</thead><tbody>{linhas}</tbody></table></div>{desc}</div>"
        )
        self._blocos.append(b)
        return self

    def add_figuras(self, figuras: list) -> "RelatorioHTML":
        """figuras: lista de (caminho, titulo, descricao).

        Cada chamada gera uma grade: 1 figura ocupa a largura toda, 2+
        ficam lado a lado em pares (a ultima, se sobrar impar, ocupa a
        largura toda). Numeracao ("Grafico N") e global e sequencial
        ao longo do relatorio inteiro. Sempre empilhadas, uma por linha
        (largura total) — sem grade lado a lado.
        """
        for item in figuras:
            caminho, titulo, descricao = (list(item) + ["", ""])[:3]
            caminho = Path(caminho)
            if not caminho.exists():
                self._blocos.append(
                    f"<p style='color:{CORES['vermelho']}'>figura nao "
                    f"encontrada: {caminho.name}</p>"
                )
                continue
            self._fig_n += 1
            rotulo = (
                f"Gráfico {self._fig_n} — {titulo}"
                if titulo
                else f"Gráfico {self._fig_n}"
            )
            b64 = base64.b64encode(caminho.read_bytes()).decode("utf-8")
            legenda = f"<figcaption>{descricao}</figcaption>" if descricao else ""
            self._blocos.append(
                f"<figure class='rev'><div class='fig-box'>"
                f"<div class='fig-titulo'>{rotulo}</div>"
                f"<img src='data:image/png;base64,{b64}' alt='{titulo or rotulo}'>"
                f"</div>{legenda}</figure>"
            )
        return self

    def add_divisor(self) -> "RelatorioHTML":
        self._blocos.append("<div class='divisor'></div>")
        return self

    def add_html(self, html_livre: str) -> "RelatorioHTML":
        self._blocos.append(html_livre)
        return self

    # ── Renderizacao ─────────────────────────────────────────────

    def _css(self) -> str:
        c = CORES
        return f"""<style>
:root {{
  --bg:{c["fundo"]}; --surf:{c["surf"]}; --borda:{c["borda"]};
  --txt:{c["texto"]}; --txt2:{c["texto2"]};
  --azul:{c["azul"]}; --verde:{c["verde"]}; --roxo:{c["roxo"]};
  --laranja:{c["laranja"]}; --vermelho:{c["vermelho"]}; --amarelo:{c["amarelo"]};
  --grad:linear-gradient(135deg,{c["azul"]},{c["roxo"]});
  --maxw:1080px;
}}
*,*::before,*::after {{ box-sizing:border-box; margin:0; padding:0; }}
html {{ scroll-behavior:smooth; }}
body {{
  background:var(--bg); color:var(--txt);
  font-family:'JetBrains Mono','Consolas','SFMono-Regular',monospace;
  font-size:14.5px; line-height:1.72; -webkit-font-smoothing:antialiased;
  overflow-x:hidden;
}}
.wrap {{ max-width:var(--maxw); margin:0 auto; padding:0 28px; }}
code,.mono {{ font-family:'JetBrains Mono','SFMono-Regular',Consolas,monospace; }}
::selection {{ background:{c["azul"]}40; }}

/* ── Barra de progresso de leitura ─────────────────────────── */
#prog {{
  position:fixed; top:0; left:0; height:3px; width:0%;
  background:var(--grad); z-index:100; transition:width .1s linear;
}}

/* ── Cabecalho ─────────────────────────────────────────────── */
.hero {{ position:relative; overflow:hidden; padding:72px 0 40px; }}
.hero::before {{
  content:''; position:absolute; top:-180px; left:50%; transform:translateX(-60%);
  width:680px; height:420px; pointer-events:none;
  background:radial-gradient(ellipse at center,{c["azul"]}26 0%,transparent 65%);
  filter:blur(48px);
}}
.hero::after {{
  content:''; position:absolute; top:-120px; right:-100px; width:460px; height:360px;
  pointer-events:none;
  background:radial-gradient(ellipse at center,{c["roxo"]}1f 0%,transparent 65%);
  filter:blur(56px);
}}
.grade {{
  position:absolute; inset:0; pointer-events:none; opacity:.5;
  background-image:radial-gradient({c["borda"]} 1px,transparent 1px);
  background-size:26px 26px;
  mask-image:linear-gradient(180deg,#000 0%,transparent 78%);
  -webkit-mask-image:linear-gradient(180deg,#000 0%,transparent 78%);
}}
.hero-in {{ position:relative; z-index:1; }}
.eyebrow {{
  display:inline-flex; align-items:center; gap:8px; font-size:11px;
  letter-spacing:.14em; text-transform:uppercase; color:var(--txt2);
  font-weight:600; margin-bottom:18px; padding:5px 13px;
  border:1px solid var(--borda); border-radius:20px; background:{c["surf"]}b3;
  font-family:'JetBrains Mono',monospace;
}}
.eyebrow::before {{
  content:''; width:6px; height:6px; border-radius:50%; background:var(--verde);
  box-shadow:0 0 0 3px {c["verde"]}33;
}}
h1 {{
  font-size:clamp(1.85em,4.1vw,2.55em); font-weight:750; line-height:1.2;
  letter-spacing:-.01em; margin-bottom:14px;
  background:linear-gradient(110deg,#fff 0%,{c["azul"]} 30%,{c["roxo"]} 60%,#fff 90%);
  background-size:220% auto; background-position:0% center;
  -webkit-background-clip:text; background-clip:text; color:transparent;
  animation:brilho 9s linear infinite;
}}
@keyframes brilho {{ to {{ background-position:220% center; }} }}
.subtitulo {{ color:var(--txt2); font-size:1.09em; }}
.tags {{ display:flex; gap:7px; flex-wrap:wrap; margin-top:22px; }}
.tag {{
  font-size:11.5px; padding:5px 12px; border-radius:7px; color:var(--txt2);
  background:{c["surf"]}; border:1px solid var(--borda);
  font-family:'JetBrains Mono',monospace; transition:.2s;
}}
.tag:hover {{ color:var(--azul); border-color:{c["azul"]}66; }}

.badges {{ display:flex; gap:8px; flex-wrap:wrap; margin-top:18px; }}
.badge {{
  display:inline-flex; align-items:center; gap:7px; font-size:11.5px;
  font-weight:620; padding:6px 13px; border-radius:20px; border:1px solid;
  font-family:'JetBrains Mono',monospace; letter-spacing:.01em;
}}
.badge-dot {{ width:6px; height:6px; border-radius:50%; flex-shrink:0; }}

.acoes {{
  display:flex; gap:11px; flex-wrap:wrap; align-items:center;
  margin-top:28px; padding-top:24px; border-top:1px solid var(--borda);
}}
.btn {{
  display:inline-flex; align-items:center; gap:9px; padding:9px 17px;
  border-radius:9px; font-size:.87em; font-weight:550; text-decoration:none;
  border:1px solid var(--borda); background:var(--surf); color:var(--txt);
  transition:.3s cubic-bezier(.16,1,.3,1);
}}
.btn svg {{ width:15px; height:15px; flex-shrink:0; }}
.btn:hover {{ transform:translateY(-2px); border-color:{c["azul"]}80;
             box-shadow:0 6px 18px -8px {c["azul"]}80; }}
.btn.primario {{
  background:var(--grad); border-color:transparent; color:#0b1020; font-weight:650;
}}
.btn.primario:hover {{ box-shadow:0 8px 22px -8px {c["roxo"]}99; }}
.autor-topo {{ margin-left:auto; text-align:right; font-size:.82em; color:var(--txt2); }}
.autor-topo b {{ color:var(--txt); display:block; font-weight:600; }}

/* ── Resumo (acima do sumario) ────────────────────────────────── */
.resumo {{
  display:flex; align-items:center; justify-content:space-between; gap:20px;
  flex-wrap:wrap; padding:16px 24px; margin:0 0 18px; border-radius:12px;
  background:{c["azul"]}0d; border:1px solid {c["azul"]}33;
}}
.resumo p {{ margin:0; color:var(--txt); font-size:.95em; max-width:640px; }}
.resumo-link {{
  display:inline-flex; align-items:center; gap:8px; padding:9px 16px;
  border-radius:9px; font-size:.85em; font-weight:550; text-decoration:none;
  border:1px solid {c["azul"]}4d; background:{c["fundo"]}b3; color:var(--azul);
  white-space:nowrap; transition:.22s;
}}
.resumo-link svg {{ width:15px; height:15px; }}
.resumo-link:hover {{
  transform:translateY(-2px); background:{c["azul"]}1f;
  box-shadow:0 6px 18px -9px {c["azul"]}99;
}}
@media (max-width:720px) {{ .resumo {{ flex-direction:column; align-items:flex-start; }} }}

/* ── Sumario ───────────────────────────────────────────────── */
.sumario {{
  background:{c["surf"]}b3; border:1px solid var(--borda); border-radius:14px;
  padding:22px 26px; margin:8px 0 44px; backdrop-filter:blur(6px);
}}
.sumario-titulo {{
  font-size:10.5px; letter-spacing:.14em; text-transform:uppercase;
  color:var(--txt2); font-weight:600; margin-bottom:14px;
  font-family:'JetBrains Mono',monospace;
}}
.sumario ol {{ list-style:none; counter-reset:s; columns:2; column-gap:36px; }}
.sumario li {{ counter-increment:s; margin-bottom:8px; break-inside:avoid; }}
.sumario a {{
  color:var(--txt); text-decoration:none; font-size:.93em;
  display:inline-flex; gap:11px; transition:.18s;
}}
.sumario a::before {{
  content:counter(s,decimal-leading-zero); color:var(--azul);
  font-family:'JetBrains Mono',monospace; font-size:11px; opacity:.75;
}}
.sumario a:hover {{ color:var(--azul); transform:translateX(3px); }}

/* ── Secoes ────────────────────────────────────────────────── */
section {{ margin:48px 0; scroll-margin-top:24px; }}
section.cont {{ margin-top:-26px; }}
h2 {{
  font-size:1.42em; font-weight:680; letter-spacing:-.005em; margin-bottom:18px;
  padding-bottom:12px; border-bottom:1px solid var(--borda);
  display:flex; align-items:center; gap:14px;
}}
.h2n {{
  font-family:'JetBrains Mono',monospace; font-size:.62em; font-weight:600;
  color:var(--azul); background:{c["azul"]}14; padding:4px 9px;
  border-radius:7px; border:1px solid {c["azul"]}2e;
}}
h3 {{ color:var(--roxo); font-size:1.1em; font-weight:620; margin:28px 0 10px; }}
p {{ margin-bottom:14px; line-height:1.78; }}
b,strong {{ color:#fff; font-weight:650; }}
code {{
  color:var(--laranja); background:{c["laranja"]}14; padding:1px 6px;
  border-radius:5px; font-size:.94em; border:1px solid {c["laranja"]}2a;
  white-space:nowrap;
}}
a {{ color:var(--azul); text-underline-offset:3px; }}

/* ── Metricas ──────────────────────────────────────────────── */
.metricas {{
  display:grid; grid-template-columns:repeat(auto-fit,minmax(155px,1fr));
  gap:13px; margin:26px 0;
}}
.metrica {{
  position:relative; overflow:hidden;
  background:{c["surf"]}d9; border:1px solid var(--borda); border-radius:13px;
  padding:19px 21px; display:flex; flex-direction:column; gap:5px;
  backdrop-filter:blur(10px); -webkit-backdrop-filter:blur(10px);
  box-shadow:0 1px 0 0 rgba(255,255,255,.03) inset,0 14px 28px -24px #000;
  transition:.3s cubic-bezier(.16,1,.3,1);
}}
.metrica:hover {{ transform:translateY(-4px); border-color:{c["borda"]};
                 box-shadow:0 1px 0 0 rgba(255,255,255,.04) inset,0 18px 34px -18px #000; }}
.m-glow {{
  position:absolute; top:0; left:0; right:0; height:2px; opacity:.75;
}}
.metrica .valor {{ font-size:1.7em; font-weight:700; line-height:1.1;
                  font-family:'JetBrains Mono',monospace; letter-spacing:-.02em; }}
.metrica .rotulo {{ color:var(--txt2); font-size:.74em; letter-spacing:.07em;
                   text-transform:uppercase; font-weight:550; }}

.kpi {{
  position:relative; background:linear-gradient(135deg,{c["surf"]}d9,{c["fundo"]}d9);
  border:1px solid var(--borda); border-radius:13px; padding:22px 26px; margin:20px 0;
  overflow:hidden; backdrop-filter:blur(10px); -webkit-backdrop-filter:blur(10px);
  box-shadow:0 1px 0 0 rgba(255,255,255,.03) inset,0 16px 32px -26px #000;
  transition:.3s cubic-bezier(.16,1,.3,1);
}}
.kpi:hover {{ transform:translateY(-3px);
             box-shadow:0 1px 0 0 rgba(255,255,255,.04) inset,0 20px 38px -20px #000; }}
.kpi::before {{
  content:''; position:absolute; left:0; top:0; bottom:0; width:3px; background:var(--acc);
}}
.kpi::after {{
  content:''; position:absolute; right:-40px; top:-40px; width:160px; height:160px;
  background:radial-gradient(circle,var(--acc) 0%,transparent 70%);
  opacity:.07; pointer-events:none;
}}
.kpi-topo {{ display:flex; justify-content:space-between; align-items:center; gap:12px; }}
.kpi-rotulo {{ color:var(--txt2); font-size:.76em; text-transform:uppercase;
              letter-spacing:.08em; font-weight:600; }}
.kpi-valor {{ font-size:2.05em; font-weight:750; font-family:'JetBrains Mono',monospace;
             line-height:1.2; margin-top:6px; letter-spacing:-.02em; }}
.kpi-nota {{ color:var(--txt2); font-size:.88em; margin-top:7px; }}
.delta {{ font-size:.78em; font-weight:650; font-family:'JetBrains Mono',monospace;
         padding:3px 10px; border-radius:20px; }}

/* ── Cards e destaques ─────────────────────────────────────── */
.card {{
  position:relative; overflow:hidden;
  background:{c["surf"]}d9; border:1px solid var(--borda); border-radius:13px;
  padding:20px 24px; margin:20px 0; backdrop-filter:blur(10px);
  -webkit-backdrop-filter:blur(10px);
  box-shadow:0 1px 0 0 rgba(255,255,255,.03) inset,0 16px 32px -26px #000;
  transition:.3s cubic-bezier(.16,1,.3,1);
}}
.card::before {{
  content:''; position:absolute; top:0; left:0; right:0; height:2px;
  background:var(--grad); opacity:.55;
}}
.card:hover {{ transform:translateY(-2px); border-color:{c["borda"]};
              box-shadow:0 1px 0 0 rgba(255,255,255,.04) inset,0 20px 38px -20px #000; }}
.card p:last-child, .dst-corpo p:last-child {{ margin-bottom:0; }}
.destaque {{
  position:relative; display:flex; gap:15px; border-radius:12px;
  padding:17px 21px; margin:22px 0; border:1px solid var(--borda);
  transition:.3s cubic-bezier(.16,1,.3,1);
}}
.destaque:hover {{ transform:translateY(-1px); }}
.dst-ico {{
  flex-shrink:0; width:30px; height:30px; border-radius:9px;
  display:flex; align-items:center; justify-content:center;
  border:1px solid var(--borda);
}}
.dst-ico svg {{ width:16px; height:16px; }}
.dst-titulo {{ font-weight:650; margin-bottom:5px; font-size:.96em; }}

.lista {{ list-style:none; margin:18px 0; }}
.lista li {{
  display:flex; gap:14px; margin-bottom:15px; align-items:flex-start;
}}
.marc {{ flex-shrink:0; width:6px; height:6px; border-radius:50%; margin-top:9px; }}
.lista .txt {{ flex:1; min-width:0; line-height:1.7; }}

/* ── Tabelas ───────────────────────────────────────────────── */
.tbl-card {{
  background:{c["surf"]}d9; border:1px solid var(--borda); border-radius:13px;
  overflow:hidden; margin:26px 0; backdrop-filter:blur(10px);
  -webkit-backdrop-filter:blur(10px);
  box-shadow:0 1px 0 0 rgba(255,255,255,.03) inset,0 16px 32px -26px #000;
  transition:.3s cubic-bezier(.16,1,.3,1);
}}
.tbl-card:hover {{ border-color:{c["azul"]}59; }}
.tbl-titulo {{
  background:{c["azul"]}14; color:var(--azul); font-weight:650; font-size:.85em;
  padding:12px 18px; border-bottom:1px solid {c["azul"]}2e; letter-spacing:.01em;
}}
.tbl-card .tbl-wrap {{ border:none; border-radius:0; margin:0; }}
.tbl-desc {{
  color:var(--txt2); font-size:.86em; padding:13px 18px 16px;
  border-top:1px solid var(--borda); line-height:1.6;
}}
.tbl-wrap {{ overflow-x:auto; margin:20px 0; border:1px solid var(--borda);
            border-radius:12px; }}
table {{ border-collapse:collapse; width:100%; font-size:.92em; }}
th,td {{ padding:12px 17px; text-align:left; border-bottom:1px solid var(--borda); }}
thead th {{
  background:{c["surf"]}; color:var(--azul); font-weight:620; font-size:.8em;
  letter-spacing:.07em; text-transform:uppercase;
  border-bottom:1px solid {c["azul"]}40;
}}
tbody tr:last-child td {{ border-bottom:none; }}
tbody tr {{ transition:background .18s; }}
tbody tr:nth-child(even) {{ background:{c["fundo"]}80; }}
tbody tr:hover {{ background:{c["azul"]}12; }}
td.idx {{ color:var(--txt2); font-weight:600; }}
table.cmp td {{ font-family:'JetBrains Mono',monospace; font-size:.95em; }}
td.win {{ color:var(--verde); font-weight:700; background:{c["verde"]}12;
         position:relative; }}
td.win::after {{
  content:''; position:absolute; left:0; top:0; bottom:0; width:2px;
  background:var(--verde);
}}

/* ── Figuras ───────────────────────────────────────────────── */
figure {{ margin:30px 0; }}
.fig-box {{
  border:1px solid var(--borda); border-radius:12px; overflow:hidden;
  background:var(--surf); transition:.3s cubic-bezier(.16,1,.3,1);
}}
.fig-box:hover {{ border-color:{c["azul"]}59; box-shadow:0 12px 30px -18px #000; }}
.fig-titulo {{
  background:{c["azul"]}14; color:var(--azul); font-weight:650; font-size:.85em;
  padding:11px 16px; border-bottom:1px solid {c["azul"]}2e; letter-spacing:.01em;
}}
figure img {{ width:100%; display:block; }}
figcaption {{
  color:var(--txt2); font-size:.86em; margin-top:11px; padding-left:14px;
  border-left:2px solid var(--borda);
}}
.divisor {{
  height:1px; margin:44px 0; border:none;
  background:linear-gradient(90deg,transparent,{c["borda"]} 20%,{c["borda"]} 80%,transparent);
}}

/* ── Rodape ────────────────────────────────────────────────── */
footer {{
  position:relative; margin-top:76px; padding:44px 0 56px; overflow:hidden;
  border-top:1px solid var(--borda);
}}
footer::before {{
  content:''; position:absolute; top:0; left:50%; transform:translateX(-50%);
  width:340px; height:2px;
  background:linear-gradient(90deg,transparent,{c["azul"]},{c["roxo"]},transparent);
}}
footer::after {{
  content:''; position:absolute; bottom:-160px; left:50%; transform:translateX(-50%);
  width:620px; height:320px; pointer-events:none;
  background:radial-gradient(ellipse at center,{c["roxo"]}14 0%,transparent 68%);
  filter:blur(46px);
}}
.assinatura {{
  position:relative; z-index:1; display:flex; align-items:center;
  gap:26px; flex-wrap:wrap; justify-content:space-between;
}}
.autor-bloco {{ display:flex; align-items:center; gap:16px; }}
.avatar {{
  width:80px; height:80px; border-radius:50%; flex-shrink:0; padding:3px;
  display:flex; align-items:center; justify-content:center;
  background:var(--grad); color:#0b1020; font-weight:750; font-size:1.3em;
  font-family:'JetBrains Mono',monospace; letter-spacing:-.02em;
  box-shadow:0 8px 24px -10px {c["roxo"]}99;
}}
.avatar-foto img {{
  width:100%; height:100%; border-radius:50%; object-fit:cover; display:block;
  object-position:50% 12%; background:{c["fundo"]};
}}
.autor-nome {{ font-size:1.1em; font-weight:660; letter-spacing:-.01em; }}
.autor-titulo {{ color:var(--txt2); font-size:.86em; margin-top:1px; }}
.links {{ display:flex; gap:10px; flex-wrap:wrap; }}
.link {{
  display:inline-flex; align-items:center; gap:9px; padding:9px 16px;
  background:var(--surf); border:1px solid var(--borda); border-radius:10px;
  color:var(--txt); text-decoration:none; font-size:.85em; font-weight:520;
  transition:.22s;
}}
.link svg {{ width:15px; height:15px; }}
.link:hover {{ transform:translateY(-2px); border-color:{c["azul"]}80;
              color:var(--azul); box-shadow:0 6px 18px -9px {c["azul"]}99; }}

#topo {{
  position:fixed; right:26px; bottom:26px; width:42px; height:42px;
  border-radius:12px; border:1px solid var(--borda); background:{c["surf"]}e6;
  color:var(--txt2); display:flex; align-items:center; justify-content:center;
  cursor:pointer; opacity:0; pointer-events:none; transition:.25s;
  backdrop-filter:blur(8px); z-index:99;
}}
#topo.on {{ opacity:1; pointer-events:auto; }}
#topo:hover {{ color:var(--azul); border-color:{c["azul"]}80; transform:translateY(-3px); }}
#topo svg {{ width:17px; height:17px; }}

/* ── Revelacao ao rolar ────────────────────────────────────── */
.rev {{ opacity:0; transform:translateY(14px); transition:opacity .55s ease,transform .55s ease; }}
.rev.vis {{ opacity:1; transform:none; }}
@media (prefers-reduced-motion:reduce) {{
  .rev {{ opacity:1; transform:none; transition:none; }}
  html {{ scroll-behavior:auto; }}
  h1 {{ animation:none; }}
}}

@media (max-width:720px) {{
  .wrap {{ padding:0 18px; }} body {{ font-size:14px; }}
  .hero {{ padding:48px 0 32px; }}
  .sumario ol {{ columns:1; }}
  .assinatura {{ flex-direction:column; align-items:flex-start; }}
  .autor-topo {{ margin-left:0; text-align:left; }}
  #topo {{ right:16px; bottom:16px; }}
}}
@media print {{
  body {{ background:#fff; color:#000; }}
  #prog,#topo,.grade {{ display:none; }}
  .rev {{ opacity:1; transform:none; }}
  figure,.tbl-wrap,footer {{ page-break-inside:avoid; }}
}}
</style>"""

    def _js(self) -> str:
        return """<script>
(function(){
  // Barra de progresso de leitura
  var p=document.getElementById('prog');
  var t=document.getElementById('topo');
  function onScroll(){
    var h=document.documentElement.scrollHeight-window.innerHeight;
    var y=window.scrollY;
    if(p) p.style.width=(h>0?(y/h)*100:0)+'%';
    if(t) t.classList.toggle('on', y>600);
  }
  window.addEventListener('scroll',onScroll,{passive:true}); onScroll();
  if(t) t.addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'});});

  // Revelacao suave dos blocos
  var els=document.querySelectorAll('.rev');
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(en){
      en.forEach(function(e){ if(e.isIntersecting){ e.target.classList.add('vis');
        io.unobserve(e.target); } });
    },{rootMargin:'0px 0px -8% 0px',threshold:.06});
    els.forEach(function(el){io.observe(el);});
  } else { els.forEach(function(el){el.classList.add('vis');}); }
})();
</script>"""

    def _badges(self) -> str:
        cores = [
            CORES["azul"],
            CORES["verde"],
            CORES["roxo"],
            CORES["laranja"],
            CORES["amarelo"],
            CORES["vermelho"],
        ]
        itens = "".join(
            f"<span class='badge' style='color:{cores[i % len(cores)]};"
            f"background:{cores[i % len(cores)]}14;"
            f"border-color:{cores[i % len(cores)]}3d'>"
            f"<span class='badge-dot' style='background:{cores[i % len(cores)]}'></span>"
            f"{s}</span>"
            for i, s in enumerate(self._skills)
        )
        return f"<div class='badges'>{itens}</div>"

    def _cabecalho(self) -> str:
        h = "<div class='hero'><div class='grade'></div><div class='wrap hero-in'>"
        if self.projeto:
            h += f"<span class='eyebrow'>{self.projeto}</span>"
        h += f"<h1>{self.titulo}</h1>"
        if self.subtitulo:
            h += f"<p class='subtitulo'>{self.subtitulo}</p>"
        if self._skills:
            h += self._badges()
        if self._tags:
            h += (
                "<div class='tags'>"
                + "".join(f"<span class='tag'>{t}</span>" for t in self._tags)
                + "</div>"
            )

        botoes = []
        if self.app_url:
            botoes.append(
                f"<a class='btn primario' href='{self.app_url}' "
                f"target='_blank' rel='noopener'>{ICO['externo']}"
                f"{self.app_label}</a>"
            )
        if self.repo_url:
            botoes.append(
                f"<a class='btn' href='{self.repo_url}' target='_blank' "
                f"rel='noopener'>{ICO['github']}Repositorio</a>"
            )
        autor = (
            f"<div class='autor-topo'><b>{self.autor_info['nome']}</b>"
            f"{datetime.now():%d/%m/%Y}</div>"
        )
        h += f"<div class='acoes'>{''.join(botoes)}{autor}</div>"
        h += "</div></div>"
        return h

    def _sumario(self) -> str:
        if len(self._secoes) < 3:
            return ""
        itens = "".join(
            f"<li><a href='#{sid}'>{tit}</a></li>" for sid, tit in self._secoes
        )
        return (
            f"<nav class='sumario'><div class='sumario-titulo'>Conteudo</div>"
            f"<ol>{itens}</ol></nav>"
        )

    def _rodape(self) -> str:
        a = self.autor_info
        links = []
        if a.get("github"):
            links.append(
                f"<a class='link' href='{a['github']}' target='_blank' "
                f"rel='noopener'>{ICO['github']}GitHub</a>"
            )
        if a.get("linkedin"):
            links.append(
                f"<a class='link' href='{a['linkedin']}' target='_blank' "
                f"rel='noopener'>{ICO['linkedin']}LinkedIn</a>"
            )
        if self.repo_url:
            zip_url = f"{self.repo_url}/archive/refs/heads/main.zip"
            links.append(
                f"<a class='link' href='{zip_url}'>{ICO['download']}Baixar projeto</a>"
            )
        if self.autor_foto_b64:
            avatar = (
                f"<div class='avatar avatar-foto'>"
                f"<img src='{self.autor_foto_b64}' alt='{a['nome']}'></div>"
            )
        else:
            avatar = f"<div class='avatar'>{_iniciais(a['nome'])}</div>"
        return f"""<footer><div class='wrap'><div class='assinatura'>
  <div class='autor-bloco'>
    {avatar}
    <div>
      <div class='autor-nome'>{a["nome"]}</div>
      <div class='autor-titulo'>{a["titulo"]}</div>
    </div>
  </div>
  <div class='links'>{"".join(links)}</div>
</div></div></footer>
<button id='topo' aria-label='Voltar ao topo'>{ICO["topo"]}</button>"""

    def render(self) -> str:
        corpo = (
            f"<div id='prog'></div>{self._cabecalho()}<div class='wrap'>"
            f"{self._resumo_html}{self._sumario()}{''.join(self._blocos)}</div>"
            f"{self._rodape()}{self._js()}"
        )
        fonts = (
            "<link rel='preconnect' href='https://fonts.googleapis.com'>"
            "<link rel='preconnect' href='https://fonts.gstatic.com' crossorigin>"
            "<link href='https://fonts.googleapis.com/css2?"
            "family=JetBrains+Mono:wght@100..800&display=swap' rel='stylesheet'>"
        )
        return (
            f"<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{self.titulo}</title>{fonts}{self._css()}</head>"
            f"<body>{corpo}</body></html>"
        )

    def salvar(self, caminho) -> Path:
        caminho = Path(caminho)
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(self.render(), encoding="utf-8")
        return caminho
