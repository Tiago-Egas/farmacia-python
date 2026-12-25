import json

from src.data_manager import carregar_data, proximo_id, salvar_data
from tests.base import TesteIsolado


class TestDataManager(TesteIsolado):
    def test_arquivo_ausente_devolve_lista_vazia_ou_padrao(self):
        self.assertEqual(carregar_data("ausente.json"), [])
        self.assertEqual(carregar_data("ausente.json", default_list=[{"id": 1}]), [{"id": 1}])

    def test_json_invalido_ou_que_nao_e_lista_devolve_padrao(self):
        (self.data_dir / "quebrado.json").write_text("{", encoding="utf-8")
        (self.data_dir / "objeto.json").write_text('{"id": 1}', encoding="utf-8")

        self.assertEqual(carregar_data("quebrado.json"), [])
        self.assertEqual(carregar_data("objeto.json", default_list=["padrao"]), ["padrao"])

    def test_erro_de_leitura_devolve_padrao(self):
        (self.data_dir / "pasta.json").mkdir()

        self.assertEqual(carregar_data("pasta.json", default_list=[]), [])

    def test_salvar_cria_pasta_e_preserva_acentos(self):
        import src.data_manager as dm

        pasta_nova = self.data_dir / "aninhada"
        dm.DATA_DIR = str(pasta_nova)
        salvar_data([{"nome": "José"}], "clientes.json")

        conteudo = (pasta_nova / "clientes.json").read_text(encoding="utf-8")
        self.assertIn("José", conteudo)
        self.assertEqual(json.loads(conteudo), [{"nome": "José"}])

    def test_proximo_id_ignora_registros_sem_id_inteiro(self):
        self.assertEqual(proximo_id([]), 1)
        self.assertEqual(
            proximo_id([{}, {"id": "9"}, {"id": 2.5}, {"id": 4}, "texto"]),
            5,
        )
