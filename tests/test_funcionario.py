from src.funcionario import Funcionario
from tests.base import TesteIsolado


class TestFuncionario(TesteIsolado):
    def test_listar_vazio(self):
        self.assertEqual(Funcionario().listar(), "Nenhum funcionário cadastrado.")

    def test_adicionar_listar_e_persistir(self):
        manager = Funcionario()

        mensagem = manager.adicionar(" Tiago ", " 0001 ")

        self.assertIn("ID: 1", mensagem)
        self.assertIn("Tiago", manager.listar())
        self.assertIn("0001", manager.listar())
        self.assertEqual(self.ler("funcionarios.json")[0]["matricula"], "0001")
        self.assertEqual(Funcionario().next_id, 2)

    def test_recusa_nome_ou_matricula_vazio(self):
        manager = Funcionario()

        self.assertIn("nome", manager.adicionar(" ", "0001"))
        self.assertIn("matrícula", manager.adicionar("Tiago", " "))
        self.assertEqual(manager.funcionarios, [])

    def test_atualizar_somente_matricula(self):
        self.gravar("funcionarios.json", [{"id": 2, "nome": "Tiago", "matricula": "0001"}])
        manager = Funcionario()

        mensagem = manager.atualizar(2, nova_matricula=" 0099 ")

        self.assertIn("atualizado", mensagem)
        self.assertEqual(manager.funcionarios[0]["nome"], "Tiago")
        self.assertEqual(manager.funcionarios[0]["matricula"], "0099")

    def test_atualizacao_invalida_nao_altera_o_registro(self):
        original = {"id": 2, "nome": "Tiago", "matricula": "0001"}
        self.gravar("funcionarios.json", [original])
        manager = Funcionario()

        self.assertIn("não encontrado", manager.atualizar(9, novo_nome="Ana"))
        self.assertIn("nome", manager.atualizar(2, novo_nome=" ", nova_matricula="0099"))
        self.assertIn("matrícula", manager.atualizar(2, nova_matricula=" "))
        self.assertEqual(manager.funcionarios[0], original)

    def test_excluir(self):
        manager = Funcionario()
        manager.adicionar("Tiago", "0001")
        manager.adicionar("Ana", "0002")

        self.assertIn("excluído", manager.excluir(1))
        self.assertIn("não encontrado", manager.excluir(1))
        self.assertEqual([item["id"] for item in manager.funcionarios], [2])
