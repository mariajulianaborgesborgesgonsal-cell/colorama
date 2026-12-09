"""Confere artefatos e coerência entre os registros do experimento."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
PASTA = ROOT / "relatorio/academico"
BASE = "841634ed2a0da5d5ac2d867db533da8131266cb2"


def ler_tabela(nome):
    with (PASTA / "tabelas" / nome).open(encoding="utf-8-sig", newline="") as arquivo:
        return list(csv.DictReader(arquivo, delimiter=";"))


def main():
    subprocess.run(["git", "merge-base", "--is-ancestor", BASE, "HEAD"], cwd=ROOT, check=True)
    total_linhas = 0
    for arquivo in sorted((ROOT / "colorama").glob("*.py")):
        git = subprocess.check_output(
            ["git", "show", f"{BASE}:colorama/{arquivo.name}"], cwd=ROOT,
        )
        assert git.replace(b"\r\n", b"\n") == arquivo.read_bytes().replace(b"\r\n", b"\n"), arquivo
        quantidade = len(git.decode("utf-8").splitlines())
        total_linhas += quantidade
    assert total_linhas == 878
    print("Código de produção coincide com o commit fixo, normalizando quebra de linha.")

    log_wheel = (PASTA / "evidencias/suite-wheel.txt").read_text("utf-8")
    assert "site-packages" in log_wheel and "Ran 52 tests" in log_wheel and log_wheel.strip().endswith("OK")
    print("Wheel instalada: 52 testes aprovados, importação a partir de site-packages.")

    piramide = ler_tabela("piramide.csv")
    assert len(piramide) == 52
    assert Counter(r["nível"] for r in piramide) == {"unidade": 40, "integração": 12}
    nomes = {(r["classe"], r["teste"]) for r in piramide}
    amostra = ler_tabela("amostra.csv")
    assert len(amostra) == 18 and all((r["classe"], r["teste"]) in nomes for r in amostra)
    assert len({(r["classe"], r["teste"]) for r in amostra}) == 18

    for fase, quantidade, linhas, branches in (("base", 52, 382, 75), ("pos", 56, 398, 83)):
        d = json.loads((PASTA / "evidencias" / f"cobertura-{fase}.json").read_text("utf-8"))
        s = d["totals"]
        assert (s["covered_lines"], s["num_statements"], s["covered_branches"], s["num_branches"]) == (
            linhas, 519, branches, 144,
        )
        nome_log = "suite-cobertura-base" if fase == "base" else "suite-pos"
        log = (PASTA / "evidencias" / f"{nome_log}.txt").read_text("utf-8")
        assert f"Ran {quantidade} tests" in log and log.strip().endswith("OK")
        assert "stdout.isatty=True" in log
        print(f"{fase}: {quantidade} testes, C0 {linhas}/519, C1 {branches}/144")

    mutacao = ler_tabela("mutacao.csv")
    for fase, esperado in (("base", 0), ("pos", 9)):
        linhas = [r for r in mutacao if r["fase"] == fase]
        assert len(linhas) == 10 and sum(r["resultado"] == "detectado" for r in linhas) == esperado
        for r in linhas:
            log = (PASTA / "evidencias/mutacao" / f'{fase}-{r["mutante"]}.txt').read_text("utf-8")
            assert ("\nFAIL: " in log) == (r["resultado"] == "detectado")
        print(f"{fase}: {esperado}/10 mutantes detectados")

    for nome in ("relatorio-colorama.pdf", "roteiro-defesa.pdf"):
        caminho = PASTA / nome
        pdf = PdfReader(caminho)
        assert all(len(p.extract_text().strip()) > 80 for p in pdf.pages)
        print(f"{nome}: {len(pdf.pages)} páginas · SHA-256 {sha256(caminho.read_bytes()).hexdigest()}")
    caminho = ROOT / "apresentacao-colorama.pdf"
    apresentacao = PdfReader(caminho, strict=True)
    assert len(apresentacao.pages) == 10
    assert all(float(p.mediabox.width) * 9 == float(p.mediabox.height) * 16
               and p.extract_text().strip() for p in apresentacao.pages)
    assert sum(len(p.images) for p in apresentacao.pages) == 3
    print(f"{caminho.name}: 10 slides · SHA-256 {sha256(caminho.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
