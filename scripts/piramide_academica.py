"""Classificação revisada pelo caminho de produção exercitado em cada caso."""
import ast
import csv
from collections import Counter
from pathlib import Path
import sys


INTEGRACAO = {
    "testInitWrapsOnWindows": "init monta o conversor e o proxy para os dois fluxos",
    "testInitDoesntWrapOnEmulatedWindows": "init consulta o conversor, com a WinAPI simulada",
    "testInitDoesntWrapOnNonWindows": "init e conversor preservam os fluxos em POSIX simulado",
    "testInitAutoresetOnWrapsOnAllPlatforms": "init e conversor instalam proxies nos fluxos",
    "testAtexitRegisteredOnlyOnce": "init inicializa os conversores reais e verifica o registro simulado",
    "testJustFixWindowsConsole": "inicialização, conversor e proxy operam em conjunto",
    "test_withPycharmStreamWrapped": "AnsiToWin32 cria StreamWrapper e o teste consulta o proxy",
    "test_native_windows_ansi": "conversor chama enable_vt_processing real com fronteira Win32 simulada",
    "testGetAttrs": "construtor de WinTerm lê atributos pela API real do Windows",
    "testFore": "construtor de WinTerm lê atributos reais antes de substituir set_console",
    "testBack": "construtor de WinTerm lê atributos reais antes de substituir set_console",
    "testStyle": "construtor de WinTerm lê atributos reais antes de substituir set_console",
}

UNIDADE = {
    "testInitDoesntWrapIfNone": "init recebe fluxos ausentes e preserva None",
    "testInitWrapOffDoesntWrapOnWindows": "wrap=False evita construção do conversor",
    "testInitWrapOffIncompatibleWithAutoresetOn": "validação de argumentos de init",
    "testAutoResetPassedOn": "init encaminha argumentos a construtor substituído",
    "testAutoResetChangeable": "init encaminha valores sucessivos a construtor substituído",
}

CRITERIO_POR_CLASSE = {
    "AnsiTest": "constantes ANSI comparadas diretamente",
    "StreamWrapperTest": "contrato do proxy com fluxo em memória ou dublês",
    "AnsiToWin32Test": "política ou processamento local do conversor com fluxos controlados",
    "IsattyTest": "contrato isatty com fluxo em memória ou ambiente temporário",
    "WinTermTest": "estado/atributos WinTerm com acesso Win32 substituído",
}


def main(base, destino):
    linhas = []
    for arquivo in sorted((base / "colorama/tests").glob("*_test.py")):
        arvore = ast.parse(arquivo.read_text(encoding="utf-8"))
        for classe in (no for no in arvore.body if isinstance(no, ast.ClassDef)):
            for teste in classe.body:
                if not isinstance(teste, ast.FunctionDef) or not teste.name.startswith("test"):
                    continue
                if teste.name in INTEGRACAO:
                    nivel, motivo = "integração", INTEGRACAO[teste.name]
                else:
                    nivel = "unidade"
                    motivo = UNIDADE.get(teste.name) or CRITERIO_POR_CLASSE[classe.name]
                linhas.append((arquivo.name, teste.lineno, classe.name, teste.name, nivel, motivo))
    with destino.open("w", encoding="utf-8-sig", newline="") as saida:
        escritor = csv.writer(saida, delimiter=";")
        escritor.writerow(("arquivo", "linha", "classe", "teste", "nível", "justificativa"))
        escritor.writerows(linhas)
    print(Counter(linha[4] for linha in linhas))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
