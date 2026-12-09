"""Normaliza caminhos dos logs para publicação, preservando uma cópia local."""
from pathlib import Path
import re
import shutil
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]


def normalizar(texto):
    raiz = r"[/\\]".join(re.escape(p) for p in ROOT.parts[0].rstrip("\\/").split("/"))
    raiz += r"[/\\]" + r"[/\\]".join(re.escape(p) for p in ROOT.parts[1:])
    texto = re.sub(raiz + r"[/\\]", "./", texto, flags=re.I)
    texto = re.sub(
        r"(?i)[a-z]:[/\\]Users[/\\][^/\\\r\n]+[/\\]AppData[/\\]Local[/\\]"
        r"Programs[/\\]Python[/\\]Python\d+[/\\]", "./python-runtime/", texto,
    )
    texto = re.sub(r"(\./[^\s\"'<>]+)", lambda m: m[0].replace("\\", "/"), texto)
    if re.search(r"(?i)(?:\b[a-z]:[/\\]|\\\\[^\\\s]+\\|[\w.%+-]+@[\w.-]+\.[a-z]{2,})", texto):
        raise ValueError("O log ainda contém caminho absoluto ou endereço de e-mail.")
    return texto.rstrip() + "\n"


def main(pasta):
    arquivos = {}
    for log in sorted(pasta.rglob("*.txt")):
        bruto = log.read_bytes()
        texto = bruto.decode("utf-16" if bruto.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig")
        arquivos[log] = normalizar(texto)
    scratch = ROOT / "sandbox/academico"
    scratch.mkdir(parents=True, exist_ok=True)
    copia = Path(tempfile.mkdtemp(prefix="logs-originais-", dir=scratch))
    shutil.copytree(pasta, copia / "evidencias")
    for log, texto in arquivos.items():
        log.write_text(texto, encoding="utf-8", newline="\n")
    print(f"{len(arquivos)} arquivo(s) revisado(s). Originais em {copia.relative_to(ROOT)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
