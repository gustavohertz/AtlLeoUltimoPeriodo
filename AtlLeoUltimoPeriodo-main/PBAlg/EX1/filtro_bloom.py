import hashlib
import math


class FiltroBloom:
    def __init__(self, capacidade, taxa_desejada):
        if capacidade <= 0 or not 0 < taxa_desejada < 1:
            raise ValueError("Use capacidade positiva e taxa entre 0 e 1.")

        self.posicoes_por_id = max(1, round(-math.log2(taxa_desejada)))

        raiz_da_taxa = taxa_desejada ** (1 / self.posicoes_por_id)
        bits_necessarios = math.ceil(
            -self.posicoes_por_id * capacidade / math.log1p(-raiz_da_taxa)
        )
        self._vetor = bytearray((bits_necessarios + 7) // 8)
        self.quantidade_bits = len(self._vetor) * 8

    def _posicoes(self, identificador):
        resumo = hashlib.shake_128(identificador.encode("utf-8")).digest(
            8 * self.posicoes_por_id
        )
        for inicio in range(0, len(resumo), 8):
            numero = int.from_bytes(resumo[inicio : inicio + 8], "big")
            yield numero % self.quantidade_bits

    def adicionar(self, identificador):
        for posicao in self._posicoes(identificador):
            byte, bit = divmod(posicao, 8)
            self._vetor[byte] |= 1 << bit

    def possivelmente_contem(self, identificador):
        for posicao in self._posicoes(identificador):
            byte, bit = divmod(posicao, 8)
            if not self._vetor[byte] & (1 << bit):
                return False
        return True
