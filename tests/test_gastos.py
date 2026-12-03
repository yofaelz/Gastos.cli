import unittest

from gastos.cli import brl
from gastos.db import Repositorio


class TestRepositorio(unittest.TestCase):
    def setUp(self):
        self.repo = Repositorio(":memory:")

    def tearDown(self):
        self.repo.fechar()

    def test_adicionar_e_listar(self):
        g = self.repo.adicionar(25.5, "Comida", "almoço", "2026-12-01")
        self.assertEqual(g.categoria, "comida")
        self.assertEqual(len(self.repo.listar()), 1)

    def test_valor_invalido(self):
        with self.assertRaises(ValueError):
            self.repo.adicionar(0, "x")
        with self.assertRaises(ValueError):
            self.repo.adicionar(-5, "x")

    def test_data_invalida(self):
        with self.assertRaises(ValueError):
            self.repo.adicionar(10, "x", data="2026-13-40")

    def test_filtro_por_mes_e_categoria(self):
        self.repo.adicionar(10, "comida", data="2026-11-10")
        self.repo.adicionar(20, "transporte", data="2026-12-02")
        self.assertEqual(len(self.repo.listar(mes="2026-12")), 1)
        self.assertEqual(len(self.repo.listar(categoria="COMIDA")), 1)
        with self.assertRaises(ValueError):
            self.repo.listar(mes="12/2026")

    def test_resumo_e_total(self):
        self.repo.adicionar(10.10, "comida", data="2026-12-01")
        self.repo.adicionar(5.20, "comida", data="2026-12-02")
        self.repo.adicionar(30, "lazer", data="2026-12-03")
        self.assertEqual(
            self.repo.resumo_por_categoria("2026-12"),
            {"lazer": 30.0, "comida": 15.3},
        )
        self.assertEqual(self.repo.total("2026-12"), 45.3)

    def test_remover(self):
        g = self.repo.adicionar(10, "x")
        self.assertTrue(self.repo.remover(g.id))
        self.assertFalse(self.repo.remover(g.id))


class TestFormatacao(unittest.TestCase):
    def test_brl(self):
        self.assertEqual(brl(1234.5), "R$ 1.234,50")
        self.assertEqual(brl(0), "R$ 0,00")


if __name__ == "__main__":
    unittest.main()
