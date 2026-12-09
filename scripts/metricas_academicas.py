"""Inventário estático com critérios explícitos para a análise acadêmica."""
import ast
import csv
from itertools import combinations
from pathlib import Path
import sys


def salvar(path, colunas, linhas):
    with path.open("w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.writer(arquivo, delimiter=";")
        escritor.writerow(colunas)
        escritor.writerows(linhas)


def decisoes(funcao):
    for no in ast.walk(funcao):
        if isinstance(no, (ast.If, ast.IfExp, ast.For, ast.While, ast.ExceptHandler)):
            yield no.lineno
        elif isinstance(no, ast.BoolOp):
            yield from [no.lineno] * (len(no.values) - 1)
        elif isinstance(no, ast.comprehension):
            yield no.target.lineno
            yield from [condicao.lineno for condicao in no.ifs]


def atributos(metodo, nomes_metodos):
    if not metodo.args.args or metodo.args.args[0].arg != "self":
        return set()
    return {
        no.attr for no in ast.walk(metodo)
        if isinstance(no, ast.Attribute) and isinstance(no.value, ast.Name)
        and no.value.id == "self" and no.attr not in nomes_metodos
    }


def dependencias(classe, classes_locais):
    nomes = {
        no.id for no in ast.walk(classe)
        if isinstance(no, ast.Name) and isinstance(no.ctx, ast.Load)
    }
    qualificados = {
        (no.value.id, no.attr) for no in ast.walk(classe)
        if isinstance(no, ast.Attribute) and isinstance(no.value, ast.Name)
    }
    internas = (nomes & classes_locais) - {classe.name}
    # Tipos da biblioteca padrão, inclusive as máscaras/estruturas de ctypes.
    tipos = {
        ("", "Structure"): "ctypes.Structure",
        ("", "COORD"): "ctypes.wintypes._COORD",
        ("win32", "COORD"): "ctypes.wintypes._COORD",
        ("wintypes", "WORD"): "ctypes.wintypes.WORD",
        ("wintypes", "SMALL_RECT"): "ctypes.wintypes.SMALL_RECT",
    }
    for excecao in ("AttributeError", "ValueError", "OSError", "TypeError", "Exception"):
        tipos["", excecao] = "builtins." + excecao
    referencias = qualificados | {("", nome) for nome in nomes}
    return sorted(internas | {tipos[r] for r in referencias & tipos.keys()})


def main(base, destino):
    modulos = {
        arquivo.name: ast.parse(arquivo.read_text(encoding="utf-8"))
        for arquivo in sorted((base / "colorama").glob("*.py"))
    }
    classes = {
        no.name for modulo in modulos.values() for no in ast.walk(modulo)
        if isinstance(no, ast.ClassDef)
    }
    linhas_classes, linhas_metodos, linhas_atributos = [], [], []
    for arquivo, modulo in modulos.items():
        for classe in (no for no in ast.walk(modulo) if isinstance(no, ast.ClassDef)):
            metodos = [no for no in classe.body if isinstance(no, ast.FunctionDef)]
            nomes = {metodo.name for metodo in metodos}
            conjuntos = [atributos(metodo, nomes) for metodo in metodos]
            pares = list(combinations(conjuntos, 2))
            q = sum(bool(a & b) for a, b in pares)
            p = len(pares) - q
            deps = dependencias(classe, classes)
            linhas_classes.append((arquivo, classe.lineno, classe.name, len(metodos),
                                  p, q, max(p - q, 0) if metodos else "",
                                  len(deps), ", ".join(deps)))
            for metodo, conjunto in zip(metodos, conjuntos, strict=True):
                linhas_atributos.append((classe.name, metodo.name, ", ".join(sorted(conjunto))))

        def medir(no, unidade):
            if isinstance(no, ast.FunctionDef):
                pontos = list(decisoes(no))
                linhas_metodos.append((arquivo, no.lineno, unidade, no.name, 1 + len(pontos),
                                       ", ".join(map(str, sorted(pontos)))))
            else:
                escopo = no.name if isinstance(no, ast.ClassDef) else unidade
                for filho in ast.iter_child_nodes(no):
                    medir(filho, escopo)

        medir(modulo, "(função de módulo)")

    salvar(destino / "classes.csv",
           ("arquivo", "linha", "classe", "métodos", "P", "Q", "LCOM", "CBO", "tipos acoplados"),
           linhas_classes)
    salvar(destino / "complexidade.csv",
           ("arquivo", "linha", "unidade", "rotina", "CC", "linhas de decisão (com multiplicidade)"),
           linhas_metodos)
    salvar(destino / "atributos-lcom.csv", ("classe", "método", "atributos diretos"), linhas_atributos)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
