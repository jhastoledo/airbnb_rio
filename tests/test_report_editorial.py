import base64

import pandas as pd
import pytest

from src.report_editorial import RelatorioEditorial, _md, _slug

PNG_1PX = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)


def test_md_converte_negrito_italico_e_codigo():
    assert _md("**a** e *b* e `c`") == (
        "<strong>a</strong> e <em>b</em> e <code>c</code>"
    )


def test_slug_remove_acentos_e_pontuacao():
    assert _slug("Quão bem ele prevê?") == "quao-bem-ele-preve"


def test_relatorio_renderiza_secoes_figura_e_tabela(tmp_path):
    figura = tmp_path / "fig.png"
    figura.write_bytes(PNG_1PX)
    tabela = pd.DataFrame({"RMSLE": [0.8, 0.5]}, index=["Dummy", "LightGBM"])

    rel = RelatorioEditorial("Título", subtitulo="Sub")
    rel.set_capa_numeros([("26,9%", "erro típico")])
    rel.add_paragrafos("Introdução com **destaque**.")
    rel.add_secao("Primeira seção", kicker="Contexto")
    rel.add_figura(figura, "Uma figura", "Legenda.")
    rel.add_tabela(tabela, destaque="LightGBM", formatos={"RMSLE": "{:.2f}"})
    caminho = rel.salvar(tmp_path / "relatorio.html")

    html = caminho.read_text(encoding="utf-8")
    assert "<h1>Título</h1>" in html
    assert "<strong>destaque</strong>" in html
    assert "id='primeira-secao'" in html
    assert "data:image/png;base64," in html
    assert "Figura 1" in html
    assert "<tr class='destaque'><th>LightGBM</th>" in html
    assert "0.50" in html


def test_figura_inexistente_levanta_erro(tmp_path):
    rel = RelatorioEditorial("Título")
    with pytest.raises(FileNotFoundError):
        rel.add_figura(tmp_path / "nao_existe.png", "Sem figura")


def test_foto_do_autor_substitui_as_iniciais(tmp_path):
    foto = tmp_path / "autor.png"
    foto.write_bytes(PNG_1PX)

    sem_foto = RelatorioEditorial("Título").render()
    com_foto = RelatorioEditorial("Título", autor_foto=foto).render()

    assert "<span class='avatar'>JT</span>" in sem_foto
    assert "<span class='avatar'><img" in com_foto
    assert "<span class='avatar-mini'><img" in com_foto
    assert "<span class='avatar'>JT</span>" not in com_foto
