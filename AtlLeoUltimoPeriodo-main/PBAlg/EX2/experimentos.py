"""Gera redes reproduzíveis e mede o processamento completo no Linux."""
import argparse
import json
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter


def gerar(pasta, n, m):
    destino = pasta / f"rede-{n}.txt"
    sorteio = random.Random(42)
    with destino.open("w", encoding="utf-8") as arquivo:
        print(n, m, file=arquivo)
        for b in range(2, n + 1):
            print(sorteio.randrange(1, b), b, sorteio.randint(1, 1000), file=arquivo)
        for _ in range(m - n + 1):
            print(sorteio.randint(1, n), sorteio.randint(1, n),
                  sorteio.randint(1, 1000), file=arquivo)
    return destino


def medir(pasta, n, m):
    rede = gerar(pasta, n, m)
    saida = pasta / f"saida-{n}.txt"
    rss = pasta / "rss.txt"
    comando = ["/usr/bin/time", "-f", "%M", "-o", str(rss), sys.executable,
               str(Path(__file__).with_name("ex2.py")), str(rede),
               "--historico", str(pasta / f"historico-{n}.txt")]
    with saida.open("w", encoding="utf-8") as arquivo:
        inicio = perf_counter()
        subprocess.run(comando, stdout=arquivo, check=True)
        tempo = perf_counter() - inicio
    linhas = saida.read_text(encoding="utf-8").splitlines()
    def valor(rotulo):
        return int(next(l for l in linhas if l.startswith(rotulo)).split(":")[1])
    selecionadas = valor("Total de conexões:")
    return dict(municipios=n, conexoes=m, selecionadas=selecionadas,
                descartadas=m-selecionadas, custo=valor("Custo total:"),
                segundos=tempo, pico_rss_kib=int(rss.read_text()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta", type=Path)
    pasta = parser.parse_args().pasta
    pasta.mkdir(parents=True, exist_ok=True)
    print(json.dumps([medir(pasta, n, n * 5) for n in (100, 5000, 50000)], indent=2))
