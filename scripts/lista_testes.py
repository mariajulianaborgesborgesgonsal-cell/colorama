"""Lista cada método de teste do colorama com métricas simples.
Uso, na raiz do repositório: python scripts/lista_testes.py
Gera: relatorio/testes.csv
"""
import ast
import csv
import pathlib

PASTA = pathlib.Path("colorama/tests")
SAIDA = pathlib.Path("relatorio/testes.csv")


def nomes_usados(no):
    usados = set()
    for n in ast.walk(no):
        if isinstance(n, ast.Name):
            usados.add(n.id)
        elif isinstance(n, ast.Attribute):
            usados.add(n.attr)
    return usados


def conta_asserts(no):
    do_unittest, do_mock = 0, 0
    for n in ast.walk(no):
        if isinstance(n, ast.Assert):
            do_unittest += 1
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
            if n.func.attr.startswith("assert_"):
                do_mock += 1
            elif n.func.attr.startswith("assert"):
                do_unittest += 1
    return do_unittest, do_mock


def main():
    linhas = []
    for arq in sorted(PASTA.glob("*_test.py")):
        arvore = ast.parse(arq.read_text(encoding="utf-8"))
        for classe in arvore.body:
            if not isinstance(classe, ast.ClassDef):
                continue
            tem_setup = any(
                isinstance(m, ast.FunctionDef) and m.name == "setUp"
                for m in classe.body
            )
            for m in classe.body:
                if isinstance(m, ast.FunctionDef) and m.name.startswith("test"):
                    usados = nomes_usados(m)
                    a_unit, a_mock = conta_asserts(m)
                    linhas.append([
                        arq.name, classe.name, m.name,
                        m.end_lineno - m.lineno + 1,
                        a_unit, a_mock,
                        "Mock" in usados or "MagicMock" in usados,
                        "patch" in usados,
                        "StringIO" in usados,
                        "sys" in usados,
                        tem_setup,
                    ])
    SAIDA.parent.mkdir(exist_ok=True)
    with SAIDA.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["arquivo", "classe", "teste", "linhas",
                    "asserts_unittest", "asserts_mock", "usa_Mock",
                    "usa_patch", "usa_StringIO", "usa_sys", "classe_tem_setUp"])
        w.writerows(linhas)
    print(f"{len(linhas)} testes listados em {SAIDA}")


main()