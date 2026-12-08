"""Gera 2 milhões de IDs únicos e consultas com presença conhecida."""
import argparse
from pathlib import Path


def identificador(i):
    # Multiplicação por um ímpar permuta os inteiros de 32 bits.
    return f"USR-{(i * 2654435761) % (2**32):08X}\n"


def gerar(pasta):
    pasta.mkdir(parents=True, exist_ok=True)
    with (pasta / "historico.txt").open("w", encoding="utf-8") as arquivo:
        arquivo.writelines(identificador(i) for i in range(2_000_000))
    with (pasta / "consultas.txt").open("w", encoding="utf-8") as arquivo:
        for i in range(500_000):
            indice = i if i % 5 == 0 else 2_000_000 + i
            arquivo.write(identificador(indice))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta", type=Path)
    gerar(parser.parse_args().pasta)
