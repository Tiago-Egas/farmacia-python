from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from src.database import sessao
from src.erros import ErroValidacao, NaoEncontrado
from src.models import ClienteModel


def _para_dict(cliente: ClienteModel) -> dict:
    return {
        "id": cliente.id,
        "nome": cliente.nome,
        "cpf": getattr(cliente, 'cpf', None),
        "telefone": cliente.telefone,
        "email": cliente.email,
    }


class Cliente:
    @property
    def clientes(self) -> list:
        with sessao() as banco:
            registros = banco.scalars(select(ClienteModel).order_by(ClienteModel.id)).all()
            return [_para_dict(cliente) for cliente in registros]

    def listar(self):
        """Exibe todos os clientes cadastrados."""
        clientes = self.clientes
        if not clientes:
            return "Nenhum cliente cadastrado."

        output = "\n--- Lista de Clientes ---\n"
        for client in clientes:
            output += f"ID: {client['id']} | Nome: {client['nome']:<25} | Telefone: {client['telefone']}\n"
            if client.get("email"):
                output += f"Email: {client['email']}\n"
            output += "---------------------------\n"
        return output

    def adicionar(self, nome: str, cpf: str, telefone: str, email: str) -> str:
        """Adiciona um novo cliente."""
        nome = (nome or "").strip()
        cpf = (cpf or "").strip()
        telefone = (telefone or "").strip()
        if not nome:
            raise ErroValidacao("O nome do cliente é obrigatório.")
        if not cpf:
            raise ErroValidacao("O CPF do cliente é obrigatório.")
        if not telefone:
            raise ErroValidacao("O telefone do cliente é obrigatório.")
        # Validação: apenas números, 11 dígitos
        if not (cpf.isdigit() and len(cpf) == 11):
            raise ErroValidacao("CPF deve conter exatamente 11 números, sem pontos ou traços.")
        with sessao() as banco:
            if banco.query(ClienteModel).filter_by(cpf=cpf).first():
                from src.erros import CpfDuplicadoErro
                raise CpfDuplicadoErro("CPF já cadastrado para outro cliente.")
            novo = ClienteModel(nome=nome, cpf=cpf, telefone=telefone, email=(email or "").strip() or None)
            banco.add(novo)
            banco.flush()
            return f"Cliente '{nome}' cadastrado com sucesso! ID: {novo.id}"

    def atualizar(self, id_atualizar: int, novo_nome=None, novo_cpf=None, novo_telefone=None, novo_email=None) -> str:
        """Atualiza informações de um cliente."""
        if novo_nome is not None:
            novo_nome = novo_nome.strip()
            if not novo_nome:
                raise ErroValidacao("O nome do cliente é obrigatório.")
        if novo_cpf is not None:
            novo_cpf = novo_cpf.strip()
            if not (novo_cpf.isdigit() and len(novo_cpf) == 11):
                raise ErroValidacao("CPF deve conter exatamente 11 números, sem pontos ou traços.")
        if novo_telefone is not None:
            novo_telefone = novo_telefone.strip()
            if not novo_telefone:
                raise ErroValidacao("O telefone do cliente é obrigatório.")

        with sessao() as banco:
            client = banco.get(ClienteModel, id_atualizar)
            if client is None:
                raise NaoEncontrado(f"Cliente com ID {id_atualizar} não encontrado.")
            if novo_nome is not None:
                client.nome = novo_nome
            if novo_cpf is not None:
                # Verifica unicidade
                if banco.query(ClienteModel).filter(ClienteModel.cpf == novo_cpf, ClienteModel.id != id_atualizar).first():
                    from src.erros import CpfDuplicadoErro
                    raise CpfDuplicadoErro("CPF já cadastrado para outro cliente.")
                client.cpf = novo_cpf
            if novo_telefone is not None:
                client.telefone = novo_telefone
            if novo_email is not None:
                client.email = novo_email.strip() or None
            return f"Cliente ID {id_atualizar} atualizado com sucesso!"

    def excluir(self, id_excluir: int) -> str:
        """Remove um cliente do cadastro."""
        with sessao() as banco:
            client = banco.get(ClienteModel, id_excluir)
            if client is None:
                raise NaoEncontrado(f"Cliente com ID {id_excluir} não encontrado.")
            try:
                banco.delete(client)
                banco.flush()
            except IntegrityError as erro:
                raise ErroValidacao("Não é possível excluir: existem vendas deste cliente.") from erro
            return f"Cliente ID {id_excluir} excluído com sucesso!"
