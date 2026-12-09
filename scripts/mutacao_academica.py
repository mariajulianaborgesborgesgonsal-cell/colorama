"""Experimento de mutação dirigido, com um mutante por cópia descartável."""
import argparse
import ast
import csv
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


MUTACOES = (
    ("M01", "if on_stderr:", "if not on_stderr:"),
    ("M02", "if mode == 0:", "if mode != 0:"),
    ("M03", "csbi.dwSize.X - csbi.dwCursorPosition.X", "csbi.dwSize.X"),
    ("M04", "cells_to_erase = csbi.dwCursorPosition.X", "cells_to_erase = csbi.dwCursorPosition.X + 1"),
    ("M05", "elif mode == 2:", "elif mode == 3:"),
    ("M06", "win32.COORD(0, csbi.dwCursorPosition.Y)", "win32.COORD(1, csbi.dwCursorPosition.Y)"),
    ("M07", "handle, ' ', cells_to_erase", "handle, '*', cells_to_erase"),
    ("M08", "handle, self.get_attrs(), cells_to_erase", "handle, 0, cells_to_erase"),
    ("M09", "cells_to_erase = csbi.dwSize.X\n", "cells_to_erase = csbi.dwSize.X - 1\n"),
    ("M10", "        else:\n            # invalid mode", "        elif mode not in (0, 1, 2):\n            # invalid mode"),
)


def criar_mutante(fonte, anterior, substituto):
    classe = next(no for no in ast.parse(fonte).body
                  if isinstance(no, ast.ClassDef) and no.name == "WinTerm")
    metodo = next(no for no in classe.body if isinstance(no, ast.FunctionDef)
                  and no.name == "erase_line")
    linhas = fonte.splitlines(keepends=True)
    trecho = "".join(linhas[metodo.lineno - 1:metodo.end_lineno])
    if anterior not in trecho:
        raise ValueError(anterior)
    return ("".join(linhas[:metodo.lineno - 1]) + trecho.replace(anterior, substituto, 1)
            + "".join(linhas[metodo.end_lineno:]))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("base", type=Path)
    cli.add_argument("pos", type=Path)
    cli.add_argument("temporarios", type=Path)
    cli.add_argument("logs", type=Path)
    cli.add_argument("tabela", type=Path)
    args = cli.parse_args()
    args.logs.mkdir(exist_ok=True)
    runner = Path(__file__).resolve().with_name("suite_academica.py")
    resultados = []
    for fase, origem, quantidade in (("base", args.base, 52), ("pos", args.pos, 56)):
        destino = Path(tempfile.mkdtemp(prefix=f"mutacao-{fase}-", dir=args.temporarios))
        shutil.copytree(origem / "colorama", destino / "colorama",
                        ignore=shutil.ignore_patterns("__pycache__"))
        arquivo = destino / "colorama/winterm.py"
        fonte = arquivo.read_text(encoding="utf-8")
        for nome, anterior, substituto in MUTACOES:
            alterado = criar_mutante(fonte, anterior, substituto)
            compile(alterado, str(arquivo), "exec")
            arquivo.write_text(alterado, encoding="utf-8")
            log = args.logs / f"{fase}-{nome}.txt"
            processo = subprocess.run(
                [sys.executable, "-B", "-X", f"pycache_prefix={destino.resolve() / nome}",
                 str(runner), str(log.resolve())],
                cwd=destino, check=False, timeout=30,
            )
            conteudo = log.read_text(encoding="utf-8")
            if f"Ran {quantidade} tests" not in conteudo or re.search(r"skipped[= ]", conteudo):
                raise RuntimeError(f"Suíte incompleta: {log}")
            casos = re.findall(r"^FAIL: (.+)$", conteudo, re.MULTILINE)
            if processo.returncode == 0:
                resultado = "sobreviveu"
            elif casos and "\nERROR:" not in conteudo:
                resultado = "detectado"
            else:
                raise RuntimeError(f"Erro de execução: {log}")
            resultados.append((fase, nome, anterior.strip().replace("\n", " "),
                               substituto.strip().replace("\n", " "), resultado, " | ".join(casos)))
    with args.tabela.open("w", newline="", encoding="utf-8-sig") as saida:
        escritor = csv.writer(saida, delimiter=";")
        escritor.writerow(("fase", "mutante", "original", "substituição", "resultado", "testes"))
        escritor.writerows(resultados)


if __name__ == "__main__":
    main()
