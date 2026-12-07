"""Planejamento de rede com Kruskal e conjuntos disjuntos."""
import argparse
from pathlib import Path


class UnionFind:
    def __init__(self, elementos):
        self.pai = {e: e for e in elementos}
        self.tamanho = {e: 1 for e in self.pai}
        self.qtd_grupos = len(self.pai)

    def find(self, x):
        raiz = x
        while self.pai[raiz] != raiz:
            raiz = self.pai[raiz]
        while x != raiz:
            proximo = self.pai[x]
            self.pai[x] = raiz
            x = proximo
        return raiz

    def union(self, a, b):
        raiz_a, raiz_b = self.find(a), self.find(b)
        if raiz_a == raiz_b:
            return False
        if self.tamanho[raiz_a] < self.tamanho[raiz_b]:
            raiz_a, raiz_b = raiz_b, raiz_a
        self.pai[raiz_b] = raiz_a
        self.tamanho[raiz_a] += self.tamanho[raiz_b]
        self.qtd_grupos -= 1
        return True

    def grupos(self):
        grupos = {}
        for municipio in self.pai:
            grupos.setdefault(self.find(municipio), []).append(municipio)
        return list(grupos.values())


def carregar(caminho):
    with caminho.open(encoding="utf-8") as arquivo:
        n, m = map(int, arquivo.readline().split())
        if n < 1 or m < 0:
            raise ValueError("N deve ser positivo e M não negativo.")
        arestas = []
        for linha in arquivo:
            if linha.strip():
                a, b, custo = map(int, linha.split())
                if not (1 <= a <= n and 1 <= b <= n and custo > 0):
                    raise ValueError("Município fora da rede ou custo inválido.")
                arestas.append((custo, a, b))
        if len(arestas) != m:
            raise ValueError("Quantidade de conexões diferente de M.")
    return n, arestas


def planejar(n, arestas):
    uf = UnionFind(range(1, n + 1))
    decisoes = []
    for custo, a, b in sorted(arestas):
        raiz_a, raiz_b = uf.find(a), uf.find(b)
        if raiz_a != raiz_b:
            uf.union(raiz_a, raiz_b)
            decisoes.append((a, b, custo, raiz_a, raiz_b, uf.qtd_grupos))
            if uf.qtd_grupos == 1:
                break
    return uf, decisoes


def executar(rede, historico, consultas):
    n, arestas = carregar(rede)
    uf, decisoes = planejar(n, arestas)
    if any(x not in uf.pai for par in consultas for x in par):
        raise ValueError("Município consultado fora da rede.")
    if rede.resolve() == historico.resolve():
        raise ValueError("Escolha caminhos diferentes para entrada e histórico.")
    print(f"=== CONECTA BRASIL ===\n\nMunicípios analisados: {n}")
    print(f"Conexões disponíveis: {len(arestas)}\n\nConexões selecionadas:")
    with historico.open("w", encoding="utf-8") as arquivo:
        for a, b, custo, raiz_a, raiz_b, restantes in decisoes:
            print(f"{a} - {b} | Custo: {custo}")
            arquivo.write(f"Conexão: {a} - {b}\nCusto: {custo}\n"
                          f"Grupos unidos (representantes): {raiz_a} e {raiz_b}\n"
                          f"Grupos independentes restantes: {restantes}\n\n")
    if uf.qtd_grupos == 1:
        custo_total = sum(d[2] for d in decisoes)
        custo_todas = sum(c for c, a, b in arestas)
        economia = custo_todas - custo_total
        percentual = 100 * economia / custo_todas if custo_todas else 0
        print(f"\nTotal de conexões: {len(decisoes)}\nCusto total: {custo_total}")
        print(f"Custo de todas as conexões: {custo_todas}\nEconomia obtida: {economia}")
        print(f"Economia percentual: {percentual:.2f}%".replace(".", ","))
        print("Situação: REDE COMPLETAMENTE CONECTADA")
    else:
        print("Situação: PROJETO INVIÁVEL")
        for i, grupo in enumerate(uf.grupos(), 1):
            print(f"Grupo {i}:", *grupo)
    for a, b in consultas:
        resposta = "SIM" if uf.find(a) == uf.find(b) else "NÃO"
        print(f"Conectados {a} e {b}? {resposta}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rede", nargs="?", type=Path, default=Path("rede.txt"))
    parser.add_argument("--historico", type=Path, default=Path("historico.txt"))
    parser.add_argument("--consultar", type=int, nargs=2, action="append", default=[])
    args = parser.parse_args()
    try:
        executar(args.rede, args.historico, args.consultar)
    except (ValueError, OSError) as erro:
        parser.exit(1, f"Erro: {erro}\n")
