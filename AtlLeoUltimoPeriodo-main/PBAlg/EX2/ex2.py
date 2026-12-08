import glob
import os

class UnionFind:
    def __init__(self, elementos):
        self.pai = {e: e for e in elementos}
        self.tamanho = {e: 1 for e in elementos}
        self.grupos_restantes = len(elementos)

    def find(self, x):
        raiz = x
        while self.pai[raiz] != raiz:
            raiz = self.pai[raiz]

        atual = x
        while atual != raiz:
            proximo = self.pai[atual]
            self.pai[atual] = raiz
            atual = proximo

        return raiz

    def union(self, a, b):
        raiz_a = self.find(a)
        raiz_b = self.find(b)

        if raiz_a == raiz_b:
            return False

        if self.tamanho[raiz_a] < self.tamanho[raiz_b]:
            raiz_a, raiz_b = raiz_b, raiz_a

        self.pai[raiz_b] = raiz_a
        self.tamanho[raiz_a] += self.tamanho[raiz_b]
        self.grupos_restantes -= 1

        return True
arquivos_teste = sorted(glob.glob("avaliacao-final-testes/q2_conecta/**/*.txt", recursive=True))

for caminho_txt in arquivos_teste:
    print(f"\n{caminho_txt}")
    arestas = []

    with open(caminho_txt, "r", encoding="utf-8") as arquivo:
        primeira_linha = next(arquivo).split()
        N = int(primeira_linha[0])
        M = int(primeira_linha[1])

        for linha in arquivo:
            linha = linha.strip()
            if not linha:
                continue

            partes = linha.split()
            municipio_a = int(partes[0])
            municipio_b = int(partes[1])
            custo = int(partes[2])

            arestas.append((custo, municipio_a, municipio_b))

    arestas.sort()
    uf = UnionFind(range(1, N + 1))  

    conexoes_selecionadas = []
    historico = []
    custo_total = 0

    for custo, a, b in arestas:
        raiz_a = uf.find(a)
        raiz_b = uf.find(b)

        if uf.union(a, b):
            conexoes_selecionadas.append((a, b, custo))
            historico.append((a, b, custo, raiz_a, raiz_b, uf.grupos_restantes))
            custo_total += custo

            if uf.grupos_restantes == 1:
                break

    with open("historico.txt", "w", encoding="utf-8") as arquivo_hist:
        arquivo_hist.write(f"=== {os.path.basename(os.path.dirname(caminho_txt))} ===\n")
        for a, b, custo, raiz_a, raiz_b, restantes in historico:
            arquivo_hist.write(f"Conexão: {a} - {b} | Custo: {custo}\n")
            arquivo_hist.write(f"Grupos unidos: {raiz_a} e {raiz_b} | Restantes: {restantes}\n\n")

    custo_todas = sum(custo for custo, a, b in arestas)
    economia = custo_todas - custo_total
    economia_percentual = (economia / custo_todas * 100) if custo_todas > 0 else 0.0
    percentual_formatado = f"{economia_percentual:.2f}".replace(".", ",")

    print(f"Municípios analisados: {N}")
    print(f"Conexões disponíveis: {len(arestas)}\n")

    print("Conexões selecionadas:")
    if len(conexoes_selecionadas) <= 30:
            for a, b, custo in conexoes_selecionadas:
                print(f"{a} - {b} | Custo: {custo}")
    else:
            print(f"({len(conexoes_selecionadas)} conexões omitidas para não lotar o terminal)")

    if uf.grupos_restantes == 1:
        print(f"Total de conexões: {len(conexoes_selecionadas)}")
        print(f"Custo total: {custo_total}\n")
        print(f"Custo de todas as conexões: {custo_todas}")
        print(f"Economia obtida: {economia}")
        print(f"Economia percentual: {percentual_formatado}%\n")
        print("Situação: REDE CONECTADA")
    else:
        print("Situação: PROJETO INVIÁVEL (Existem grupos isolados)")
        
        grupos = {}
        for m in range(1, N + 1):
            grupos.setdefault(uf.find(m), []).append(m)
            
        for i, lista in enumerate(grupos.values(), 1):
            print(f"Grupo {i}: {lista}")

