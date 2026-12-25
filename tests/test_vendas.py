from src.medicamento import Medicamento
from src.vendas import Venda
from tests.base import TesteIsolado


class TestVenda(TesteIsolado):
    def setUp(self):
        super().setUp()
        self.gravar("medicamentos.json", [{"id": 1, "nome": "Dipirona", "quantidade": 10, "preco": 4.5}])
        self.gravar("clientes.json", [{"id": 1, "nome": "Ana", "telefone": "111", "email": None}])
        self.gravar("vendas.json", [])
        self.medicamentos = Medicamento()
        self.vendas = Venda(self.medicamentos)

    def test_listar_vazio(self):
        self.assertEqual(self.vendas.listar(), "Nenhuma venda registrada.")

    def test_registrar_venda_baixa_estoque_e_calcula_total(self):
        mensagem = self.vendas.registrar_venda(1, 1, 2)

        self.assertIn("ID: 1", mensagem)
        self.assertIn("R$ 9.00", mensagem)
        self.assertEqual(self.medicamentos.medicamentos[0]["quantidade"], 8)
        self.assertEqual(self.ler("medicamentos.json")[0]["quantidade"], 8)
        self.assertEqual(self.ler("vendas.json")[0]["valor_total"], 9.0)
        self.assertFalse(self.vendas.vendas[0]["devolvida"])
        self.assertIn("CONCLUÍDA", self.vendas.listar())

    def test_recusa_venda_invalida_sem_mexer_no_estoque(self):
        self.assertIn("maior que zero", self.vendas.registrar_venda(1, 1, 0))
        self.assertIn("Cliente não encontrado", self.vendas.registrar_venda(9, 1, 1))
        self.assertIn("Medicamento não encontrado", self.vendas.registrar_venda(1, 9, 1))
        self.assertIn("estoque", self.vendas.registrar_venda(1, 1, 11))

        self.assertEqual(self.medicamentos.medicamentos[0]["quantidade"], 10)
        self.assertEqual(self.vendas.vendas, [])

    def test_devolucao_repoe_estoque_uma_unica_vez(self):
        self.vendas.registrar_venda(1, 1, 4)

        primeira = self.vendas.registrar_devolucao(1)
        segunda = self.vendas.registrar_devolucao(1)

        self.assertIn("Estoque atualizado", primeira)
        self.assertIn("já foi devolvida", segunda)
        self.assertEqual(self.medicamentos.medicamentos[0]["quantidade"], 10)
        self.assertEqual(self.vendas.vendas[0]["quantidade"], 0)
        self.assertEqual(self.vendas.vendas[0]["valor_total"], 0.0)
        self.assertIn("DEVOLVIDA", self.vendas.listar())
        self.assertEqual(self.ler("vendas.json")[0]["devolvida"], True)

    def test_devolucao_inexistente_ou_sem_medicamento_nao_altera_a_venda(self):
        self.vendas.registrar_venda(1, 1, 1)
        self.medicamentos.medicamentos.clear()

        self.assertIn("não encontrada", self.vendas.registrar_devolucao(99))
        self.assertIn("Não foi possível reverter estoque", self.vendas.registrar_devolucao(1))
        self.assertEqual(self.vendas.vendas[0]["quantidade"], 1)
        self.assertFalse(self.vendas.vendas[0]["devolvida"])

    def test_proximo_id_continua_depois_das_vendas_salvas(self):
        self.gravar("vendas.json", [{
            "id": 5,
            "cliente": 1,
            "medicamento": 1,
            "quantidade": 1,
            "valor_total": 4.5,
            "data": "2026-12-20T10:00:00",
            "devolvida": False,
        }])
        vendas = Venda(self.medicamentos)

        vendas.registrar_venda(1, 1, 1)

        self.assertEqual(vendas.vendas[-1]["id"], 6)
