from io import StringIO
from unittest.mock import patch

import main
from src.cliente import Cliente
from src.funcionario import Funcionario
from src.medicamento import Medicamento
from tests.base import TesteIsolado


class TestConversores(TesteIsolado):
    def test_inteiro_opcional(self):
        self.assertIsNone(main._opcional_int("   "))
        self.assertEqual(main._opcional_int(" 8 "), 8)
        with self.assertRaises(ValueError):
            main._opcional_int("abc")

    def test_decimal_opcional_aceita_virgula_ou_ponto(self):
        self.assertIsNone(main._opcional_float("  "))
        self.assertEqual(main._opcional_float("10,50"), 10.5)
        self.assertEqual(main._opcional_float("10.50"), 10.5)
        with self.assertRaises(ValueError):
            main._opcional_float("dez")


class TestMenus(TesteIsolado):
    def executar(self, entradas):
        saida = StringIO()
        with patch("builtins.input", side_effect=entradas), patch("sys.stdout", saida):
            main.main()
        return saida.getvalue()

    def test_menu_principal_rejeita_opcao_e_sai(self):
        saida = self.executar(["9", "5"])

        self.assertIn("Opção inválida", saida)
        self.assertIn("Saindo do sistema", saida)

    def test_menu_de_medicamentos(self):
        saida = self.executar([
            "1", "1", "Dipirona", "abc",
            "1", "Dipirona", "10", "12.5",
            "3", "x",
            "3", "1", "Novalgina", "", "10,50",
            "4", "1",
            "2",
            "9",
            "5",
            "5",
        ])

        self.assertIn("números válidos", saida)
        self.assertIn("adicionado com sucesso", saida)
        self.assertIn("preço inválido", saida)
        self.assertIn("atualizado com sucesso", saida)
        self.assertIn("excluído com sucesso", saida)
        self.assertIn("Nenhum medicamento cadastrado", saida)
        self.assertIn("Opção inválida", saida)
        self.assertEqual(Medicamento().medicamentos, [])

    def test_atualizacao_de_medicamento_rejeita_preco_invalido(self):
        self.gravar("medicamentos.json", [{"id": 1, "nome": "Dipirona", "quantidade": 4, "preco": 8}])

        saida = self.executar(["1", "3", "1", "", "", "abc", "5", "5"])

        self.assertIn("preço inválido", saida)
        self.assertEqual(Medicamento().medicamentos[0]["preco"], 8)

    def test_menu_de_clientes(self):
        saida = self.executar([
            "3",
            "1", "Ana", "489999", "ana@example.com",
            "2",
            "3", "abc",
            "3", "1", "Ana Souza", "", "",
            "4", "1",
            "9",
            "5",
            "5",
        ])

        self.assertIn("cadastrado com sucesso", saida)
        self.assertIn("ana@example.com", saida)
        self.assertIn("ID inválido", saida)
        self.assertIn("atualizado com sucesso", saida)
        self.assertIn("excluído com sucesso", saida)
        self.assertEqual(Cliente().clientes, [])

    def test_menu_de_funcionarios(self):
        saida = self.executar([
            "2",
            "1", "Tiago", "0001",
            "2",
            "3", "abc",
            "3", "1", "", "0002",
            "4", "1",
            "9",
            "5",
            "5",
        ])

        self.assertIn("cadastrado com sucesso", saida)
        self.assertIn("0001", saida)
        self.assertIn("ID inválido", saida)
        self.assertIn("atualizado com sucesso", saida)
        self.assertIn("excluído com sucesso", saida)
        self.assertEqual(Funcionario().funcionarios, [])

    def test_menu_de_vendas(self):
        self.gravar("medicamentos.json", [{"id": 1, "nome": "Dipirona", "quantidade": 10, "preco": 5}])
        self.gravar("clientes.json", [{"id": 1, "nome": "Ana", "telefone": "111", "email": None}])
        self.gravar("vendas.json", [])

        saida = self.executar([
            "4",
            "1", "abc",
            "1", "1", "1", "2",
            "2", "x",
            "2", "1",
            "3",
            "9",
            "4",
            "5",
        ])

        self.assertIn("quantidade inválida", saida)
        self.assertIn("Venda registrada", saida)
        self.assertIn("ID de venda inválido", saida)
        self.assertIn("Devolução registrada", saida)
        self.assertIn("DEVOLVIDA", saida)
        self.assertIn("Opção inválida", saida)
        self.assertEqual(Medicamento().medicamentos[0]["quantidade"], 10)
