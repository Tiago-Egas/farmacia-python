from decimal import Decimal, InvalidOperation

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from src.database import sessao
from src.erros import ErroValidacao, NaoEncontrado
from src.models import MedicamentoModel


def _dinheiro(valor) -> Decimal:
    try:
        return Decimal(str(valor)).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError) as erro:
        raise ErroValidacao("O preço não pode ser negativo.") from erro


def _para_dict(med: MedicamentoModel) -> dict:
    return {
        "id": med.id,
        "nome": med.nome,
        "validade": getattr(med, 'validade', None),
        "quantidade": med.quantidade,
        "preco": float(med.preco),
    }


class Medicamento:
    @property
    def medicamentos(self) -> list:
        with sessao() as banco:
            registros = banco.scalars(select(MedicamentoModel).order_by(MedicamentoModel.id)).all()
            return [_para_dict(med) for med in registros]

    def listar(self):
        """Exibe todos os medicamentos cadastrados."""
        medicamentos = self.medicamentos
        if not medicamentos:
            return "Nenhum medicamento cadastrado."

        output = "\n--- Lista de Medicamentos ---\n"
        for med in medicamentos:
            output += (
                f"ID: {med['id']} | Nome: {med['nome']:<25} | "
                f"Qtde: {med['quantidade']:<5} | Preço: R$ {med['preco']:.2f}\n"
            )
        return output

    def adicionar(self, nome: str, validade, quantidade: int, preco: float):
        """Adiciona um novo medicamento e salva o estoque."""
        from datetime import datetime
        nome = (nome or "").strip()
        if not nome:
            raise ErroValidacao("O nome do medicamento é obrigatório.")
        if not validade:
            raise ErroValidacao("A validade do medicamento é obrigatória.")
        if quantidade < 0:
            raise ErroValidacao("A quantidade não pode ser negativa.")
        if preco < 0:
            raise ErroValidacao("O preço não pode ser negativo.")
        # Validação de validade
        if isinstance(validade, str):
            try:
                validade = datetime.fromisoformat(validade)
            except Exception:
                raise ErroValidacao("Data de validade inválida. Use o formato YYYY-MM-DD.")
        if validade < datetime.now():
            from src.erros import MedicamentoVencidoErro
            raise MedicamentoVencidoErro("Não é permitido cadastrar medicamento vencido.")
        with sessao() as banco:
            novo = MedicamentoModel(nome=nome, validade=validade, quantidade=quantidade, preco=_dinheiro(preco))
            banco.add(novo)
            banco.flush()
            return f"Medicamento '{nome}' adicionado com sucesso! ID: {novo.id}"

    def atualizar(self, id_atualizar: int, nome=None, validade=None, quantidade=None, preco=None) -> str:
        """Atualiza informações de um medicamento."""
        if nome is not None:
            nome = nome.strip()
            if not nome:
                raise ErroValidacao("O nome do medicamento é obrigatório.")
        if validade is not None:
            from datetime import datetime
            if isinstance(validade, str):
                try:
                    validade = datetime.fromisoformat(validade)
                except Exception:
                    raise ErroValidacao("Data de validade inválida. Use o formato YYYY-MM-DD.")
            if validade < datetime.now():
                from src.erros import MedicamentoVencidoErro
                raise MedicamentoVencidoErro("Não é permitido atualizar para medicamento vencido.")
        if quantidade is not None and quantidade < 0:
            raise ErroValidacao("A quantidade não pode ser negativa.")
        if preco is not None and preco < 0:
            raise ErroValidacao("O preço não pode ser negativo.")

        with sessao() as banco:
            med = banco.get(MedicamentoModel, id_atualizar)
            if med is None:
                raise NaoEncontrado(f"Medicamento com ID {id_atualizar} não encontrado.")
            if nome is not None:
                med.nome = nome
            if validade is not None:
                med.validade = validade
            if quantidade is not None:
                med.quantidade = quantidade
            if preco is not None:
                med.preco = _dinheiro(preco)
            return f"Medicamento ID {id_atualizar} atualizado com sucesso!"

    def excluir(self, id_excluir: int) -> str:
        """Remove um medicamento do cadastro."""
        with sessao() as banco:
            med = banco.get(MedicamentoModel, id_excluir)
            if med is None:
                raise NaoEncontrado(f"Medicamento com ID {id_excluir} não encontrado.")
            try:
                banco.delete(med)
                banco.flush()
            except IntegrityError as erro:
                raise ErroValidacao("Não é possível excluir: existem vendas deste medicamento.") from erro
            return f"Medicamento ID {id_excluir} excluído com sucesso!"
