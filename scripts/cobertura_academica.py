"""Extrai C0 e C1 dos JSONs do coverage.py; não usa a taxa combinada."""
import csv
import json
from pathlib import Path
import sys


def tabela(pasta):
    linhas = []
    for fase in ("base", "pos"):
        dados = json.loads((pasta / "evidencias" / f"cobertura-{fase}.json").read_text("utf-8"))
        itens = [("Total", dados["totals"])]
        for caminho, arquivo in dados["files"].items():
            nome = Path(caminho).name
            itens.append((nome, arquivo["summary"]))
            if nome == "winterm.py":
                itens.append(("WinTerm.erase_line", arquivo["functions"]["WinTerm.erase_line"]["summary"]))
        for unidade, s in itens:
            linhas.append((fase, unidade, s["covered_lines"], s["num_statements"],
                           s["percent_statements_covered"], s["covered_branches"], s["num_branches"],
                           s["percent_branches_covered"] if s["num_branches"] else ""))
    with (pasta / "tabelas/cobertura.csv").open("w", newline="", encoding="utf-8-sig") as saida:
        w = csv.writer(saida, delimiter=";")
        w.writerow(("fase", "unidade", "comandos cobertos", "comandos executáveis", "C0 (%)",
                    "saídas cobertas", "saídas possíveis", "C1 (%)"))
        w.writerows(linhas)


if __name__ == "__main__":
    tabela(Path(sys.argv[1]))
