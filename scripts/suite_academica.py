"""Executa a descoberta original e grava o log sem redirecionar stdout."""
import argparse
import platform
from pathlib import Path
import sys
import unittest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--instalado", action="store_true",
                        help="busca testes no pacote importável no ambiente")
    args = parser.parse_args()
    if not args.instalado:
        sys.path.insert(0, str(Path.cwd()))
    import colorama

    pacote = Path(colorama.__file__).resolve().parent
    suite = unittest.defaultTestLoader.discover(
        str(pacote / "tests"), pattern="*_test.py", top_level_dir=str(pacote.parent),
    )
    with args.log.open("w", encoding="utf-8") as log:
        print(platform.platform(), sys.version, file=log)
        print(f"stdout.isatty={sys.stdout.isatty()}", file=log)
        print(f"Colorama {colorama.__version__} de {colorama.__file__}", file=log)
        result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    print(f"{result.testsRun} executados, {len(result.skipped)} pulados, log: {args.log}")
    return 0 if result.wasSuccessful() and not result.skipped else 1


if __name__ == "__main__":
    raise SystemExit(main())
