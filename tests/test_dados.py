import unittest

from src.dados import carregar, por_contrato, separar


class TestDados(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dados = carregar()

    def test_base_publicada(self):
        self.assertEqual(self.dados.shape, (7043, 33))
        self.assertEqual(self.dados["Total Charges"].isna().sum(), 11)

    def test_exclusao_de_rotulos_e_identificadores(self):
        x, y = separar(self.dados)
        self.assertEqual(y.sum(), 1869)
        self.assertFalse(set(x) & {"CustomerID", "CLTV", "Churn Label", "Churn Value",
                                   "Churn Score", "Churn Reason"})

    def test_contratos(self):
        resumo = por_contrato(self.dados)
        self.assertEqual(resumo.clientes.sum(), len(self.dados))
        self.assertEqual(resumo.cancelamentos.sum(), 1869)
        self.assertAlmostEqual(resumo.loc["Month-to-month", "taxa"], 1655 / 3875)
