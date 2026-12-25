from src.medicamento import Medicamento
from tests.base import TesteIsolado


class TestMedicamento(TesteIsolado):
    def test_listar_vazio(self):
        self.assertEqual(Medicamento().listar(), "Nenhum medicamento cadastrado.")

    def test_adicionar_listar_e_persistir(self):
        manager = Medicamento()

        mensagem = manager.adicionar("  Dipirona  ", 20, 10)
        listagem = manager.listar()

        self.assertIn("ID: 1", mensagem)
        self.assertIn("Dipirona", listagem)
        self.assertIn("R$ 10.00", listagem)
        self.assertEqual(self.ler("medicamentos.json")[0]["nome"], "Dipirona")
        self.assertEqual(Medicamento().medicamentos[0]["quantidade"], 20)

    def test_recusa_dados_invalidos_sem_gravar(self):
        manager = Medicamento()

        self.assertIn("nome", manager.adicionar("   ", 1, 1))
        self.assertIn("negativa", manager.adicionar("Dipirona", -1, 1))
        self.assertIn("negativo", manager.adicionar("Dipirona", 1, -1))
        self.assertEqual(manager.medicamentos, [])
        self.assertFalse((self.data_dir / "medicamentos.json").exists())

    def test_atualiza_somente_campos_informados(self):
        self.gravar("medicamentos.json", [{"id": 3, "nome": "Dipirona", "quantidade": 5, "preco": 8}])
        manager = Medicamento()

        mensagem = manager.atualizar(3, quantidade=12)

        self.assertIn("atualizado", mensagem)
        self.assertEqual(manager.medicamentos[0]["nome"], "Dipirona")
        self.assertEqual(manager.medicamentos[0]["quantidade"], 12)
        self.assertEqual(manager.medicamentos[0]["preco"], 8)

    def test_atualizacao_invalida_nao_altera_o_registro(self):
        self.gravar("medicamentos.json", [{"id": 3, "nome": "Dipirona", "quantidade": 5, "preco": 8}])
        manager = Medicamento()

        self.assertIn("não encontrado", manager.atualizar(9, nome="Novo"))
        self.assertIn("obrigatório", manager.atualizar(3, nome="  "))
        self.assertIn("negativa", manager.atualizar(3, nome="Novo", quantidade=-1))
        self.assertEqual(manager.medicamentos[0], {"id": 3, "nome": "Dipirona", "quantidade": 5, "preco": 8})

    def test_excluir_e_manter_sequencia_de_ids(self):
        manager = Medicamento()
        manager.adicionar("Dipirona", 1, 1)
        manager.adicionar("Paracetamol", 1, 2)

        self.assertIn("excluído", manager.excluir(1))
        self.assertIn("não encontrado", manager.excluir(1))
        self.assertIn("ID: 3", manager.adicionar("Ibuprofeno", 1, 3))
        self.assertEqual([item["id"] for item in manager.medicamentos], [2, 3])

    def test_proximo_id_continua_a_partir_do_maior_existente(self):
        self.gravar("medicamentos.json", [{"id": 7, "nome": "Soro", "quantidade": 1, "preco": 3}])

        self.assertEqual(Medicamento().next_id, 8)
