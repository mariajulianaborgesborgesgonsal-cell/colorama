"""Recria os slides acadêmicos em PDF com ReportLab."""
from io import BytesIO
from pathlib import Path
import re
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

import entregaveis_academicos as originais


LARGURA, ALTURA = 960, 540
FONTES = Path("C:/Windows/Fonts")


def obter_slides(destino):
    arquivo = originais.PASTA / "apresentacao-colorama.pptx"
    if arquivo.is_file():
        return Presentation(arquivo)
    _, cobertura, _ = originais.dados()
    imagens = {
        "pirâmide": originais.PASTA / "figuras/piramide.png",
        "cobertura": originais.PASTA / "figuras/cobertura.png",
        "mutação": originais.PASTA / "figuras/mutacao.png",
    }
    pasta_original = originais.PASTA
    try:
        originais.PASTA = destino.parent
        originais.slides(cobertura, imagens)
    finally:
        originais.PASTA = pasta_original
    return Presentation(destino.with_suffix(".pptx"))


def cor(rgb):
    return HexColor("#" + str(rgb))


def pontos(emu):
    return emu / 12700


def texto(pdf, quadro, x, topo, largura, altura, tamanho_padrao=17):
    x += pontos(quadro.margin_left)
    y = topo - pontos(quadro.margin_top)
    limite = topo - altura
    largura -= pontos(quadro.margin_left + quadro.margin_right)
    for p in quadro.paragraphs:
        f = p.font
        nome = "Codigo" if f.name == "Consolas" else "TextoNegrito" if f.bold else "Texto"
        tamanho = f.size.pt if f.size else tamanho_padrao
        pdf.setFont(nome, tamanho)
        pdf.setFillColor(cor(f.color.rgb))
        for linha in simpleSplit(p.text, nome, tamanho, largura) or [""]:
            y -= tamanho
            if linha:
                if y < limite - 2:
                    raise ValueError(f"Texto excede a caixa: {p.text}")
                pdf.drawString(x, y, linha)
            y -= tamanho * 0.16
        y -= p.space_after.pt if p.space_after else 0


def tabela(pdf, objeto, x, topo):
    y = topo
    for i, linha in enumerate(objeto.rows):
        h = pontos(linha.height)
        esquerda = x
        for j, celula in enumerate(linha.cells):
            w = pontos(objeto.columns[j].width)
            pdf.setFillColor(cor(celula.fill.fore_color.rgb))
            pdf.setStrokeColor(HexColor("#FFFFFF"))
            pdf.rect(esquerda, y - h, w, h, fill=1, stroke=1)
            texto(pdf, celula.text_frame, esquerda, y - 5, w, h - 5)
            esquerda += w
        y -= h


def renderizar(deck, destino):
    for nome, arquivo in (
        ("Texto", "arial.ttf"), ("TextoNegrito", "arialbd.ttf"), ("Codigo", "consola.ttf"),
    ):
        pdfmetrics.registerFont(TTFont(nome, str(FONTES / arquivo)))
    pdf = canvas.Canvas(str(destino), pagesize=(LARGURA, ALTURA), pageCompression=1)
    pdf.setTitle("Colorama · análise de software e testes")
    for s in deck.slides:
        pdf.setFillColor(cor(s.background.fill.fore_color.rgb))
        pdf.rect(0, 0, LARGURA, ALTURA, fill=1, stroke=0)
        for shape in s.shapes:
            x, y = pontos(shape.left), ALTURA - pontos(shape.top)
            w, h = pontos(shape.width), pontos(shape.height)
            if shape.has_text_frame:
                texto(pdf, shape.text_frame, x, y, w, h)
            elif shape.has_table:
                tabela(pdf, shape.table, x, y)
            elif shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                pdf.drawImage(ImageReader(BytesIO(shape.image.blob)), x, y - h, w, h)
            else:
                raise ValueError(f"Elemento de slide desconhecido: {shape.shape_type}")
        pdf.showPage()
    pdf.save()


def validar(deck, destino):
    arquivo = PdfReader(destino, strict=True)
    assert len(arquivo.pages) == len(deck.slides) == 10
    for slide, pagina in zip(deck.slides, arquivo.pages, strict=True):
        assert float(pagina.mediabox.width) == LARGURA
        assert float(pagina.mediabox.height) == ALTURA
        extraido = re.sub(r"\s+", " ", pagina.extract_text())
        figuras = 0
        for shape in slide.shapes:
            if shape.has_text_frame:
                quadros = [shape.text_frame]
            elif shape.has_table:
                quadros = [c.text_frame for c in shape.table.iter_cells()]
            else:
                quadros = []
                figuras += shape.shape_type == MSO_SHAPE_TYPE.PICTURE
            for quadro in quadros:
                for p in quadro.paragraphs:
                    assert re.sub(r"\s+", " ", p.text).strip() in extraido, p.text
        assert len(pagina.images) == figuras


if __name__ == "__main__":
    destino = Path(sys.argv[1]).resolve()
    slides = obter_slides(destino)
    renderizar(slides, destino)
    validar(slides, destino)
    print(f"{len(slides.slides)} páginas 16:9, texto, tabelas e gráficos verificados.")
