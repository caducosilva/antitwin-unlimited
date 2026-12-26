# -*- coding: utf-8 -*-
"""Testes com arquivos reais em pasta temporária. Rodar: python -m unittest discover testes"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import antitwin_unlimited as at
from registro import ERRO, SEM_DADOS, SUCESSO, Registro


class Duplicados(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.pasta = Path(self._tmp.name) / "fotos"
        self.pasta.mkdir()
        at.BASE_DIR = Path(self._tmp.name)
        self.log = Registro("teste", Path(self._tmp.name) / "logs")

    def tearDown(self):
        self._tmp.cleanup()

    def criar(self, nome, dados):
        caminho = self.pasta / nome
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_bytes(dados)
        return caminho

    def nomes(self):
        return sorted(p.name for p in self.pasta.rglob("*") if p.is_file())

    def test_simulacao_nao_apaga(self):
        self.criar("a.jpg", b"x" * 100)
        self.criar("a_1.jpg", b"x" * 100)
        self.assertEqual(at.executar(self.pasta, False, self.log), SUCESSO)
        self.assertEqual(self.nomes(), ["a.jpg", "a_1.jpg"])

    def test_apaga_so_a_copia(self):
        self.criar("foto.jpg", b"x" * 100)
        for copia in ("foto_1.jpg", "foto (2).jpg", "foto - Copia.jpg", "sub/foto.jpg"):
            self.criar(copia, b"x" * 100)
        self.assertEqual(at.executar(self.pasta, True, self.log), SUCESSO)
        self.assertEqual(self.nomes(), ["foto.jpg"])
        self.assertTrue((self.pasta / "foto.jpg").exists())

    def test_mesmo_comeco_e_fim_diferente(self):
        self.criar("a.bin", b"x" * 70000 + b"1")
        self.criar("b.bin", b"x" * 70000 + b"2")
        self.assertEqual(at.executar(self.pasta, True, self.log), SEM_DADOS)
        self.assertEqual(len(self.nomes()), 2)

    def test_vazios_ficam(self):
        self.criar("a.txt", b"")
        self.criar("b.txt", b"")
        self.assertEqual(at.executar(self.pasta, True, self.log), SEM_DADOS)

    def test_atalho_nunca_causa_perda(self):
        real = self.criar("sub/pasta/arquivo_original.bin", b"y" * 100)
        try:
            os.symlink(real, self.pasta / "z.bin")
        except OSError:
            self.skipTest("sem permissão para criar atalho")
        self.assertEqual(at.executar(self.pasta, True, self.log), SEM_DADOS)
        self.assertTrue(real.exists())

    def test_link_fisico_nao_conta_como_copia(self):
        real = self.criar("a.bin", b"y" * 100)
        os.link(real, self.pasta / "b.bin")
        self.assertEqual(at.executar(self.pasta, True, self.log), SEM_DADOS)

    def test_mudou_durante_a_analise(self):
        a = self.criar("a.bin", b"1" * 50)
        b = self.criar("b.bin", b"2" * 50)
        self.assertFalse(at.conteudo_igual(a, b))

    def test_pasta_inexistente(self):
        self.assertEqual(at.executar(self.pasta / "nada", True, self.log), ERRO)


if __name__ == "__main__":
    unittest.main()
