import json
import tempfile
import unittest
from pathlib import Path

import src.data_manager as dm

REAL_DATA = Path(dm.BASE_DIR) / "data"


class TesteIsolado(unittest.TestCase):
    """Cada teste grava em uma pasta temporária e não mexe nos JSON do projeto."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.data_dir = Path(self._tmp.name)
        self._data_dir_original = dm.DATA_DIR
        dm.DATA_DIR = str(self.data_dir)
        self._snap = self._fotografar_dados_reais()

    def tearDown(self):
        dm.DATA_DIR = self._data_dir_original
        self._tmp.cleanup()
        atual = self._fotografar_dados_reais()
        if atual != self._snap:
            self._restaurar_dados_reais()
            self.fail("O teste alterou os arquivos JSON reais em data/.")

    def gravar(self, filename, dados):
        destino = self.data_dir / filename
        destino.write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
        return destino

    def ler(self, filename):
        return json.loads((self.data_dir / filename).read_text(encoding="utf-8"))

    @staticmethod
    def _fotografar_dados_reais():
        if not REAL_DATA.exists():
            return {}
        return {path.name: path.read_bytes() for path in REAL_DATA.glob("*.json")}

    def _restaurar_dados_reais(self):
        REAL_DATA.mkdir(parents=True, exist_ok=True)
        atual = {path.name for path in REAL_DATA.glob("*.json")}
        for nome, conteudo in self._snap.items():
            (REAL_DATA / nome).write_bytes(conteudo)
        for nome in atual - self._snap.keys():
            (REAL_DATA / nome).unlink()
