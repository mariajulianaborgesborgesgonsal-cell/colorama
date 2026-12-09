"""Gera relatório, roteiro, gráficos e apresentação a partir das evidências locais."""
import csv
from collections import Counter
from pathlib import Path
import re
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    Image as PdfImage, PageBreak, Paragraph, Preformatted, SimpleDocTemplate,
    Spacer, Table, TableStyle,
)


PASTA = Path(__file__).resolve().parents[1] / "relatorio/academico"
AZUL = "#17324D"
VERDE = "#087C70"
CINZA = "#516779"
CLARO = "#EEF5F6"
BRANCO = "#FFFFFF"


def tabela_csv(nome):
    with (PASTA / "tabelas" / nome).open(encoding="utf-8-sig", newline="") as arquivo:
        return list(csv.DictReader(arquivo, delimiter=";"))


def porcentagem(valor):
    return f"{float(valor):.2f}%".replace(".", ",") if valor else "—"


def dados():
    piramide = Counter(linha["nível"] for linha in tabela_csv("piramide.csv"))
    cobertura = {
        (r["fase"], r["unidade"]): r for r in tabela_csv("cobertura.csv")
    }
    mutacao = Counter((r["fase"], r["resultado"]) for r in tabela_csv("mutacao.csv"))
    return piramide, cobertura, mutacao


def font(tamanho, bold=False):
    nome = "arialbd.ttf" if bold else "arial.ttf"
    try:
        return ImageFont.truetype(nome, tamanho)
    except OSError:
        return ImageFont.load_default(size=tamanho)


def grafico(nome, titulo, linhas, maximo, legenda):
    largura, altura = 1240, 210 + len(linhas) * 100
    tela = Image.new("RGB", (largura, altura), CLARO)
    d = ImageDraw.Draw(tela)
    d.text((56, 35), titulo, font=font(38, True), fill=AZUL)
    for i, (rotulo, valor, texto, cor) in enumerate(linhas):
        y = 122 + i * 100
        d.text((56, y + 8), rotulo, font=font(27, True), fill=AZUL)
        d.rounded_rectangle((365, y, 1055, y + 48), 9, fill="#D8E6E9")
        if valor:
            d.rounded_rectangle((365, y, 365 + 690 * valor / maximo, y + 48), 9, fill=cor)
        d.text((1080, y + 7), texto, font=font(29, True), fill=AZUL)
    d.text((56, altura - 51), legenda, font=font(24), fill=CINZA)
    caminho = PASTA / "figuras" / nome
    tela.save(caminho)
    return caminho


def figuras(piramide, cobertura, mutacao):
    (PASTA / "figuras").mkdir(exist_ok=True)
    niveis = [
        (nome.capitalize(), piramide[nome], str(piramide[nome]), cor)
        for nome, cor in (("sistema", AZUL), ("integração", CINZA), ("unidade", VERDE))
    ]
    cobertura_total = []
    for metrica in ("C0", "C1"):
        for fase, nome, cor in (("base", "Antes", CINZA), ("pos", "Depois", VERDE)):
            taxa = cobertura[fase, "Total"][f"{metrica} (%)"]
            cobertura_total.append((f"{metrica} · {nome}", float(taxa), porcentagem(taxa), cor))
    mutantes = []
    for fase, nome, cor in (("base", "Antes", CINZA), ("pos", "Depois", VERDE)):
        mortos = mutacao[fase, "detectado"]
        total = mortos + mutacao[fase, "sobreviveu"]
        mutantes.append((nome, mortos, f"{mortos}/{total}", cor))
    return {
        "pirâmide": grafico("piramide.png", "Pirâmide de testes da versão fixa", niveis, 52,
                            "Quantidade de métodos na suíte original · escala de 0 a 52"),
        "cobertura": grafico("cobertura.png", "Cobertura do pacote antes e depois", cobertura_total,
                             100, "C0 · linhas executáveis    C1 · saídas de decisão"),
        "mutação": grafico("mutacao.png", "Mutantes detectados em erase_line", mutantes, 10,
                           "Mesmos 10 mutantes nas duas fases · escore bruto"),
    }


def estilos():
    est = getSampleStyleSheet()
    for item in est.byName.values():
        item.textColor = colors.HexColor(AZUL)
    est["Normal"].fontSize = 10
    est["Normal"].leading = 14
    est["Normal"].spaceAfter = 8
    est["Title"].alignment = TA_LEFT
    est["Title"].fontSize = 28
    est["Title"].leading = 32
    est["Title"].spaceAfter = 18
    est["Heading1"].fontSize = 18
    est["Heading1"].leading = 22
    est["Heading2"].fontSize = 13
    est["Heading2"].leading = 17
    est.add(ParagraphStyle("Celula", fontSize=8, leading=10, textColor=colors.HexColor(AZUL),
                           splitLongWords=True))
    est.add(ParagraphStyle("CabecalhoTabela", parent=est["Celula"], fontName="Helvetica-Bold",
                           textColor=colors.white))
    est.add(ParagraphStyle("Codigo", fontName="Courier", fontSize=7.5, leading=9,
                           textColor=colors.HexColor(AZUL), backColor=colors.HexColor(CLARO),
                           spaceBefore=5, spaceAfter=9))
    return est


def paragrafo(linha, estilo):
    texto = escape(linha.replace("`", ""))
    texto = re.sub(r"(https://[^ ]+)", r'<link href="\1" color="#087C70">\1</link>', texto)
    return Paragraph(texto, estilo)


def markdown(texto, est):
    elementos, codigo, pendente = [], None, []

    def paragrafo_pendente():
        if pendente:
            elementos.append(paragrafo(" ".join(pendente), est["Normal"]))
            pendente.clear()

    for linha in texto.splitlines():
        if linha.startswith("```"):
            if codigo is None:
                paragrafo_pendente()
                codigo = []
            else:
                elementos.append(Preformatted("\n".join(codigo), est["Codigo"], maxLineLength=103))
                codigo = None
        elif codigo is not None:
            codigo.append(linha)
        elif linha.startswith("### "):
            paragrafo_pendente()
            elementos.append(paragrafo(linha[4:], est["Heading2"]))
        elif linha.startswith("## "):
            paragrafo_pendente()
            elementos.append(paragrafo(linha[3:], est["Heading1"]))
        elif linha.startswith("# "):
            paragrafo_pendente()
            elementos.append(paragrafo(linha[2:], est["Title"]))
        elif re.match(r"^\d+\. ", linha):
            paragrafo_pendente()
            elementos.append(paragrafo(linha, est["Normal"]))
        elif linha:
            pendente.append(linha)
        else:
            paragrafo_pendente()
    paragrafo_pendente()
    return elementos


def tabela_pdf(colunas, linhas, larguras, est, margem=5):
    dados_tabela = [[paragrafo(str(c), est["CabecalhoTabela"]) for c in colunas]]
    dados_tabela.extend([[paragrafo(str(c), est["Celula"]) for c in linha] for linha in linhas])
    t = Table(dados_tabela, colWidths=larguras, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(AZUL)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor(CLARO)]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), margem),
        ("BOTTOMPADDING", (0, 0), (-1, -1), margem),
    ]))
    return t


def pdf_imagem(caminho, largura=490):
    with Image.open(caminho) as im:
        w, h = im.size
    return PdfImage(str(caminho), width=largura, height=largura * h / w, hAlign="LEFT")


def salvar_pdf(caminho, titulo, elementos):
    def rodape(canvas, doc):
        canvas.setStrokeColor(colors.HexColor("#D8E6E9"))
        canvas.line(46, 42, A4[0] - 46, 42)
        canvas.setFillColor(colors.HexColor(CINZA))
        canvas.setFont("Helvetica", 8)
        canvas.drawString(46, 29, titulo)
        canvas.drawRightString(A4[0] - 46, 29, str(doc.page))

    doc = SimpleDocTemplate(str(caminho), pagesize=A4, title=titulo, author="",
                            topMargin=45, bottomMargin=56, leftMargin=46, rightMargin=46)
    doc.build(elementos, onFirstPage=rodape, onLaterPages=rodape)


def linha_cobertura(cobertura, fase, unidade):
    d = cobertura[fase, unidade]
    c0 = f'{d["comandos cobertos"]}/{d["comandos executáveis"]} · {porcentagem(d["C0 (%)"])}'
    c1 = (f'{d["saídas cobertas"]}/{d["saídas possíveis"]} · {porcentagem(d["C1 (%)"])}'
          if d["C1 (%)"] else "Sem saídas contabilizadas")
    return c0, c1


def relatorio(cobertura, imagens):
    est = estilos()
    analise = (PASTA / "analise.md").read_text(encoding="utf-8")
    partes = re.split(r"(?m)(?=^## )", analise)
    elementos = markdown(partes[0], est)
    elementos += markdown(
        "Relatório de atividade acadêmica · versão fixa e contribuição de testes\n\n"
        "Resultados principais. A suíte passou de 52 para 56 testes aprovados. "
        "No pacote, C0 foi de 73,60% a 76,69% e C1 foi de 52,08% a 57,64%. "
        "Em erase_line, as quatro adições cobriram os 16 comandos e as oito saídas. "
        "O experimento dirigido detectou nove dos dez mutantes após a contribuição.\n\n"
        "Escopo. O código de produção foi preservado. A confirmação da reserva e a "
        "comparação com as definições do livro dependem de informação da disciplina.",
        est,
    )
    for parte in partes[1:]:
        if parte.startswith(("## 2.", "## 3.", "## 4.", "## 5.", "## 6.", "## 7.", "## Bônus")):
            elementos.append(PageBreak())
        elementos.extend(markdown(parte, est))
        if parte.startswith("## 2."):
            elementos.append(pdf_imagem(imagens["pirâmide"]))
        if parte.startswith("## 3."):
            linhas = [(u, *linha_cobertura(cobertura, "base", u))
                      for fase, u in cobertura if fase == "base"]
            elementos.append(tabela_pdf(("Unidade na base", "C0", "C1"), linhas, [150, 172, 172], est))
        if parte.startswith("## 4."):
            classes = [(r["classe"], r["métodos"], r["LCOM"] or "—", r["CBO"], r["tipos acoplados"] or "—")
                       for r in tabela_csv("classes.csv")]
            elementos.append(tabela_pdf(("Classe", "Mét.", "LCOM", "CBO", "Tipos acoplados"), classes,
                                        [145, 38, 42, 35, 234], est))
        if parte.startswith("## 5."):
            amostra = []
            for r in tabela_csv("amostra.csv"):
                first = " · ".join(f"{letra} {r[letra]}" for letra in "FIRST")
                amostra.append((r["teste"], r["comportamento"], f'{r["locais"]} / {r["execuções Windows"]}',
                                first, r["dublês e justificativa"]))
            elementos.append(tabela_pdf(("Método", "Comportamento", "Assert. local / execução", "FIRST",
                                         "Dublês e observações"), amostra, [96, 100, 59, 71, 168], est))
        if parte.startswith("## 6."):
            trecho = (PASTA / "refatoracao.md").read_text(encoding="utf-8")
            secoes = re.split(r"(?m)(?=^## )", trecho)[1:]
            for secao in secoes:
                elementos.extend(markdown(re.sub(r"^## ", "### ", secao), est))
        if parte.startswith("## 7."):
            linhas = [(f"{u} · {fase}", *linha_cobertura(cobertura, fase, u))
                      for u in ("Total", "winterm.py", "WinTerm.erase_line")
                      for fase in ("base", "pos")]
            elementos.append(tabela_pdf(("Unidade e fase", "C0", "C1"), linhas, [178, 158, 158], est))
            elementos.append(Spacer(1, 12))
            elementos.append(pdf_imagem(imagens["cobertura"]))
        if parte.startswith("## Bônus"):
            elementos.append(pdf_imagem(imagens["mutação"]))
    elementos.append(PageBreak())
    elementos.extend(markdown(
        "## Apêndice A. Complexidade por rotina\n\n"
        "Inventário de declarações def no código de produção. A coluna da direita identifica "
        "as linhas de decisão e repete o número quando existem múltiplos pontos na mesma linha. "
        "As duas lambdas de fallback em win32.py ficam fora do inventário de declarações def.",
        est))
    cc = [(r["arquivo"], r["linha"], r["unidade"], r["rotina"], r["CC"],
           r["linhas de decisão (com multiplicidade)"] or "—") for r in tabela_csv("complexidade.csv")]
    elementos.append(tabela_pdf(("Arquivo", "Linha", "Unidade", "Método/função", "CC", "Decisões"),
                                cc, [75, 32, 100, 126, 28, 133], est, margem=3))
    elementos.append(PageBreak())
    reproducao = (PASTA / "reproducao.md").read_text(encoding="utf-8")
    elementos.extend(markdown(reproducao.replace("# Reprodução", "## Apêndice B. Reprodução", 1), est))
    salvar_pdf(PASTA / "relatorio-colorama.pdf", "Colorama · relatório acadêmico", elementos)


def slide_texto(slide, texto, x, y, w, h, tamanho=23, cor=AZUL, bold=False, fonte="Arial"):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.word_wrap = True
    for i, linha in enumerate(texto.splitlines()):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = linha
        p.font.name = fonte
        p.font.size = Pt(tamanho)
        p.font.bold = bold
        p.font.color.rgb = RGBColor.from_string(cor[1:])
        p.space_after = Pt(9)
    return shape


def ppt_tabela(slide, cabecalho, linhas, x, y, larguras):
    caixa = slide.shapes.add_table(len(linhas) + 1, len(cabecalho), Inches(x), Inches(y),
                                  Inches(sum(larguras)), Inches(0.55 * (len(linhas) + 1)))
    t = caixa.table
    for i, largura in enumerate(larguras):
        t.columns[i].width = Inches(largura)
    for i, linha in enumerate([cabecalho, *linhas]):
        for j, texto in enumerate(linha):
            celula = t.cell(i, j)
            celula.text = texto
            celula.fill.solid()
            celula.fill.fore_color.rgb = RGBColor.from_string((AZUL if i == 0 else CLARO)[1:])
            p = celula.text_frame.paragraphs[0]
            p.font.name = "Arial"
            p.font.size = Pt(17)
            p.font.color.rgb = RGBColor.from_string((BRANCO if i == 0 else AZUL)[1:])


def slides(cobertura, imagens):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

    def slide(titulo, tempo, notas):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = RGBColor.from_string("F7FAFA")
        slide_texto(s, titulo, 0.65, 0.43, 12, 0.85, 34, bold=True)
        slide_texto(s, f"COLORAMA  /  {len(prs.slides):02d}     {tempo}", 0.65, 7.0, 12, 0.3, 10, VERDE)
        s.notes_slide.notes_text_frame.text = notas
        return s

    def imagem(s, nome, x=0.7, y=1.65, largura=8.2):
        s.shapes.add_picture(str(imagens[nome]), Inches(x), Inches(y), width=Inches(largura))

    s = slide("Colorama · análise de software e testes", "0:00–1:00",
              "Explique ANSI e Win32. Mostre a tag do Git e a finalidade do congelamento.")
    slide_texto(s, "Biblioteca Python para cores e estilos no terminal\n"
                "BSD-3-Clause · projeto aberto de terceiros\n"
                "6 arquivos de produção · 878 linhas físicas\n"
                "Tag versao-analise · versão 0.4.7dev1", 0.75, 1.7, 11.8, 3.2)
    slide_texto(s, "841634ed2a0da5d5ac2d867db533da8131266cb2", 0.75, 5.35, 11, 0.65,
                19, VERDE, fonte="Consolas")

    s = slide("Build e suíte de referência", "1:00–2:15",
              "Wheel instalada em ambiente separado, com 52 testes aprovados. A cobertura "
              "inicial veio da árvore exportada. "
              "Explique por que gravar o log pelo runner preserva TTY.")
    slide_texto(s, "Windows 11 · Python 3.14.3 x64\n"
                "Compilação de bytecode, sdist e wheel concluídos\n"
                "Suíte aprovada na árvore fixa e na wheel instalada\n"
                "52 aprovados · 0 falhas · 0 erros · 0 pulos", 0.75, 1.75, 11.6, 3.5)
    slide_texto(s, "Terminal interativo necessário para 10 testes de inicialização",
                0.75, 5.55, 11.6, 0.6, 20, VERDE)

    s = slide("Pirâmide de testes", "2:15–3:30",
              "O critério é a fronteira que o caso atravessa. Demos ficam fora da suíte.")
    imagem(s, "pirâmide")
    slide_texto(s, "Unidade\ntestExtractParams\n\nIntegração\ntest_native_windows_ansi",
                9.15, 1.9, 3.75, 3.9, 18)

    s = slide("Cobertura inicial", "3:30–5:00",
              "C0 aproxima comandos por linhas executáveis. C1 mede transições de linha, "
              "sem medir cada condição booleana. Mostre por que erase_line foi escolhido.")
    linhas = [(u, *linha_cobertura(cobertura, "base", u))
              for u in ("Total", "ansitowin32.py", "win32.py", "winterm.py", "WinTerm.erase_line")]
    ppt_tabela(s, ("Escopo", "C0 · comandos", "C1 · saídas"), linhas, 0.75, 1.7, [4.1, 3.5, 3.5])
    slide_texto(s, "A lacuna em erase_line cobre os três modos válidos e o retorno para modo inválido.",
                0.75, 5.65, 11.7, 0.75, 19, VERDE)

    s = slide("Coesão, acoplamento e decisões", "5:00–7:00",
              "LCOM = max(P − Q, 0). StreamWrapper tem 19 pares disjuntos e 17 com interseção. "
              "CBO conta tipos explícitos. CC de erase_line é 1 + 4. Fórmulas do livro pendentes.")
    ppt_tabela(s, ("Métrica", "Exemplo", "Resultado"), [
        ("LCOM", "StreamWrapper", "19 − 17 = 2"),
        ("CBO", "WinTerm", "2 tipos explícitos"),
        ("CC", "WinTerm.erase_line", "1 + 4 = 5"),
    ], 0.75, 1.8, [2.25, 4.1, 4.75])
    slide_texto(s, "AST e contagens auditáveis. A equivalência com as fórmulas da disciplina "
                "depende da confirmação do livro.", 0.75, 4.65, 11.6, 1.25, 21, VERDE)

    s = slide("FIRST e dublês em 18 testes", "7:00–9:00",
              "Use um teste de conversão, um de TTY e um de interação. Aponte a falta "
              "de evidência sobre quando cada método foi escrito.")
    slide_texto(s, "Fast · Independent · Repeatable · Self-validating · Timely\n"
                "StreamTTY fornece um fluxo funcional em memória\n"
                "SetConsoleMode verifica a chamada ao console\n"
                "testDelegatesWrite verifica existência da chamada\n"
                "Setup com TTY condiciona a repetição de alguns casos", 0.75, 1.75, 11.7, 4.4, 22)

    s = slide("Testabilidade de erase_line", "9:00–10:30",
              "A implementação original consulta e escreve no console. Mostre que o cálculo "
              "puro preserva o contrato para entradas inteiras. A refatoração é uma proposta.")
    slide_texto(s, "Antes · cálculo dentro do método que faz I/O", 0.75, 1.55, 11.8, 0.55, 22, bold=True)
    slide_texto(s, "csbi = win32.GetConsoleScreenBufferInfo(handle)\n"
                "cells_to_erase = csbi.dwSize.X - csbi.dwCursorPosition.X", 0.75, 2.18, 11.8, 1.25, 19, fonte="Consolas")
    slide_texto(s, "Proposta · extrair o cálculo de faixa para um helper puro", 0.75, 3.65, 11.8, 0.55, 22, bold=True)
    slide_texto(s, "self.assertEqual(_line_erase_span(0, 80, 12, 5),\n"
                "                 (12, 5, 68))", 0.75, 4.28, 11.8, 1.3, 19, fonte="Consolas")

    s = slide("Quatro novos testes, mesma produção", "10:30–12:30",
              "Mostre os quatro cenários e o stub de buffer. C0 sobe 3,08 p.p. e C1 sobe 5,56 p.p. "
              "Os 56 testes passaram. Explique o escopo da WinAPI simulada.")
    imagem(s, "cobertura", largura=8.2)
    slide_texto(s, "56 testes aprovados\n\nerase_line\n16/16 comandos\n8/8 saídas\n\n"
                "Modos 0, 1 e 2\nModo inválido", 9.12, 1.8, 3.7, 4.8, 18)

    s = slide("Mutação dirigida em erase_line", "12:30–14:00",
              "M03 troca 68 por 80 e falha. M10 é equivalente para modos inteiros. "
              "O escore bruto é 9/10. Sem o equivalente documentado é 9/9 na amostra.")
    imagem(s, "mutação")
    slide_texto(s, "M03: 68 → 80\nDetectado pelo teste do cursor\n\n"
                "M10: equivalente\nSobrevive no domínio inteiro", 9.1, 1.75, 3.8, 4.0, 18)

    s = slide("Da lacuna de cobertura ao poder de detecção", "14:00–14:30",
              "Feche com a diferença entre executar uma linha e avaliar o seu comportamento.")
    slide_texto(s, "A cobertura revelou um método inteiro sem exercício.\n"
                "Quatro testes verificaram as decisões e os argumentos.\n"
                "Nove mutantes foram detectados pela suíte ampliada.", 0.75, 1.85, 11.7, 3.65, 26)
    slide_texto(s, "Evidências em relatorio/academico · comandos em reproducao.md",
                0.75, 5.75, 11.7, 0.5, 17, VERDE)
    prs.save(PASTA / "apresentacao-colorama.pptx")


def main():
    piramide, cobertura, mutacao = dados()
    imagens = figuras(piramide, cobertura, mutacao)
    relatorio(cobertura, imagens)
    est = estilos()
    roteiro = markdown((PASTA / "roteiro.md").read_text(encoding="utf-8"), est)
    salvar_pdf(PASTA / "roteiro-defesa.pdf", "Colorama · roteiro de estudo", roteiro)


if __name__ == "__main__":
    main()
