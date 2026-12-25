from sqlalchemy import select

from src.database import sessao
from src.erros import ErroValidacao, NaoEncontrado
from src.models import FuncionarioModel


def _para_dict(func: FuncionarioModel) -> dict:
    return {"id": func.id, "nome": func.nome, "matricula": func.matricula}


class Funcionario:
    @property
    def funcionarios(self) -> list:
        with sessao() as banco:
            registros = banco.scalars(select(FuncionarioModel).order_by(FuncionarioModel.id)).all()
            return [_para_dict(func) for func in registros]

    def listar(self):
        """Exibe todos os funcionários cadastrados."""
        funcionarios = self.funcionarios
        if not funcionarios:
            return "Nenhum funcionário cadastrado."

        output = "\n--- Lista de Funcionários ---\n"
        for func in funcionarios:
            output += f"ID: {func['id']} | Nome: {func['nome']:<25} | Matrícula: {func['matricula']}\n"
        return output

    def adicionar(self, nome: str, matricula: str) -> str:
        """Adiciona um novo funcionário."""
        nome = (nome or "").strip()
        matricula = (matricula or "").strip()
        if not nome:
            raise ErroValidacao("O nome do funcionário é obrigatório.")
        if not matricula:
            raise ErroValidacao("A matrícula do funcionário é obrigatória.")

        with sessao() as banco:
            novo = FuncionarioModel(nome=nome, matricula=matricula)
            banco.add(novo)
            banco.flush()
            return f"Funcionário '{nome}' cadastrado com sucesso! ID: {novo.id}"

    def atualizar(self, id_atualizar: int, novo_nome=None, nova_matricula=None) -> str:
        """Atualiza informações de um funcionário."""
        if novo_nome is not None:
            novo_nome = novo_nome.strip()
            if not novo_nome:
                raise ErroValidacao("O nome do funcionário é obrigatório.")
        if nova_matricula is not None:
            nova_matricula = nova_matricula.strip()
            if not nova_matricula:
                raise ErroValidacao("A matrícula do funcionário é obrigatória.")

        with sessao() as banco:
            func = banco.get(FuncionarioModel, id_atualizar)
            if func is None:
                raise NaoEncontrado(f"Funcionário com ID {id_atualizar} não encontrado.")
            if novo_nome is not None:
                func.nome = novo_nome
            if nova_matricula is not None:
                func.matricula = nova_matricula
            return f"Funcionário ID {id_atualizar} atualizado com sucesso!"

    def excluir(self, id_excluir: int) -> str:
        """Remove um funcionário do cadastro."""
        with sessao() as banco:
            func = banco.get(FuncionarioModel, id_excluir)
            if func is None:
                raise NaoEncontrado(f"Funcionário com ID {id_excluir} não encontrado.")
            banco.delete(func)
            return f"Funcionário ID {id_excluir} excluído com sucesso!"
