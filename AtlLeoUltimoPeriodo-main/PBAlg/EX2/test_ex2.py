import contextlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ex2 import executar, planejar


class TesteRede(unittest.TestCase):
    def rodar(self, nome, consultas):
        with TemporaryDirectory() as pasta, contextlib.redirect_stdout(io.StringIO()) as saida:
            historico = Path(pasta) / "historico.txt"
            executar(Path(__file__).with_name(nome), historico, consultas)
            return saida.getvalue(), historico.read_text(encoding="utf-8")

    def test_exemplo(self):
        saida, historico = self.rodar("rede.txt", [(2, 7)])
        for trecho in ("Custo total: 33", "Economia obtida: 55", "62,50%", "2 e 7? SIM"):
            self.assertIn(trecho, saida)
        grupos = [int(l.split(": ")[1]) for l in historico.splitlines()
                  if l.startswith("Grupos independentes")]
        self.assertEqual(grupos, [6, 5, 4, 3, 2, 1])

    def test_desconectada(self):
        saida, _ = self.rodar("rede_desconectada.txt", [(1, 3), (3, 6)])
        for trecho in ("INVIÁVEL", "Grupo 1: 1 2 3", "Grupo 2: 4 5", "Grupo 3: 6",
                       "1 e 3? SIM", "3 e 6? NÃO"):
            self.assertIn(trecho, saida)

    def test_empates_paralelas_e_laco(self):
        arestas = [(1, 1, 1), (3, 1, 2), (2, 1, 2), (2, 2, 1),
                   (2, 2, 3), (2, 1, 3)]
        uf, decisoes = planejar(3, arestas)
        self.assertEqual((uf.qtd_grupos, len(decisoes), sum(d[2] for d in decisoes)),
                         (1, 2, 4))

    def test_um_municipio(self):
        uf, decisoes = planejar(1, [])
        self.assertEqual((uf.grupos(), decisoes), ([[1]], []))
