import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")


def carregar_data(filename: str, default_list=None) -> list:
    """Tenta carregar dados de um arquivo JSON específico."""
    filepath = os.path.join(DATA_DIR, filename)
    if not os.path.exists(filepath):
        print(f"Aviso: Arquivo {filename} não encontrado. Criando em memória.")
        return default_list if default_list is not None else []

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            print(f"Erro: {filename} não contém uma lista. Iniciando com lista vazia.")
            return default_list if default_list is not None else []
        return data
    except json.JSONDecodeError:
        print(f"Erro ao decodificar JSON de {filename}. Iniciando com lista vazia.")
        return default_list if default_list is not None else []
    except Exception as e:
        print(f"Erro inesperado ao carregar {filename}: {e}. Iniciando com lista vazia.")
        return default_list if default_list is not None else []


def salvar_data(data_list: list, filename: str):
    """Salva a lista de dados em um arquivo JSON."""
    os.makedirs(DATA_DIR, exist_ok=True)
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data_list, f, indent=4, ensure_ascii=False)
    print(f"\n[Sistema]: Dados de {filename} salvos com sucesso.")


def proximo_id(registros: list) -> int:
    """Calcula o próximo ID a partir dos registros já carregados."""
    ids = []
    for item in registros:
        if isinstance(item, dict) and isinstance(item.get("id"), int):
            ids.append(item["id"])
    return max(ids) + 1 if ids else 1
