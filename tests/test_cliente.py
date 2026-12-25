from src.cliente import Cliente
from tests.base import TesteIsolado


class TestCliente(TesteIsolado):
    def test_listar_vazio(self):
        self.assertEqual(Cliente().listar(), "Nenhum cliente cadastrado.")

    def test_adicionar_com_e_sem_email(self):
        manager = Cliente()

        com_email = manager.adicionar(" Ana ", " 489999 ", " ana@example.com ")
        sem_email = manager.adicionar("Bruno", "123", "   ")
        listagem = manager.listar()

        self.assertIn("ID: 1", com_email)
        self.assertIn("ID: 2", sem_email)
        self.assertIn("ana@example.com", listagem)
        self.assertEqual(listagem.count("Email:"), 1)
        self.assertIsNone(manager.clientes[1]["email"])
        self.assertEqual(self.ler("clientes.json")[0]["telefone"], "489999")

    def test_recusa_nome_ou_telefone_vazio(self):
        manager = Cliente()

        self.assertIn("nome", manager.adicionar(" ", "123", ""))
        self.assertIn("telefone", manager.adicionar("Ana", "  ", "a@a.com"))
        self.assertEqual(manager.clientes, [])

    def test_atualizar_mantem_campos_omitidos_e_limpa_email(self):
        self.gravar("clientes.json", [{"id": 4, "nome": "Ana", "telefone": "111", "email": "a@a.com"}])
        manager = Cliente()

        manager.atualizar(4, novo_telefone=" 222 ", novo_email="  ")

        self.assertEqual(manager.clientes[0]["nome"], "Ana")
        self.assertEqual(manager.clientes[0]["telefone"], "222")
        self.assertIsNone(manager.clientes[0]["email"])

    def test_atualizacao_invalida_nao_grava_parcial(self):
        original = {"id": 4, "nome": "Ana", "telefone": "111", "email": "a@a.com"}
        self.gravar("clientes.json", [original])
        manager = Cliente()

        self.assertIn("não encontrado", manager.atualizar(8, novo_nome="Bia"))
        self.assertIn("nome", manager.atualizar(4, novo_nome=" ", novo_telefone="333"))
        self.assertIn("telefone", manager.atualizar(4, novo_telefone=" "))
        self.assertEqual(manager.clientes[0], original)
        self.assertEqual(self.ler("clientes.json"), [original])

    def test_excluir(self):
        manager = Cliente()
        manager.adicionar("Ana", "111", "")

        self.assertIn("excluído", manager.excluir(1))
        self.assertIn("não encontrado", manager.excluir(1))
        self.assertEqual(manager.listar(), "Nenhum cliente cadastrado.")
        self.assertEqual(self.ler("clientes.json"), [])
