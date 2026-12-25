from datetime import datetime
from decimal import Decimal

from sqlalchemy import select

from src.database import sessao
from src.erros import ErroValidacao, NaoEncontrado
from src.models import ClienteModel, MedicamentoModel, VendaModel


def _para_dict(venda: VendaModel) -> dict:
    return {
        "id": venda.id,
        "cliente_id": venda.cliente_id,
        "medicamento_id": venda.medicamento_id,
        "quantidade": venda.quantidade,
        "valor_total": float(venda.valor_total),
        "data": venda.data.isoformat(),
        "devolvida": venda.devolvida,
    }


class Venda:
    @property
    def vendas(self) -> list:
        with sessao() as banco:
            registros = banco.scalars(select(VendaModel).order_by(VendaModel.id)).all()
            return [_para_dict(venda) for venda in registros]

    def listar(self):
        """Exibe todas as vendas registradas."""
        vendas = self.vendas
        if not vendas:
            return "Nenhuma venda registrada."

        output = "\n--- Histórico de Vendas ---\n"
        for venda in vendas:
            status = "DEVOLVIDA" if venda.get("devolvida") else "CONCLUÍDA"
            data = str(venda.get("data", ""))[:10]
            output += (
                f"ID: {venda['id']} | Cliente: {venda['cliente_id']} | "
                f"Med: {venda['medicamento_id']} | Data: {data} | "
                f"Total: R$ {venda['valor_total']:.2f} | {status}\n"
            )
            output += f"  [Qtde: {venda['quantidade']}] \n"
        return output

    def registrar_venda(self, id_cliente: int, id_medicamento: int, quantidade: int) -> str:
        """Realiza a venda, verifica estoque e atualiza o estoque."""
        if quantidade <= 0:
            raise ErroValidacao("A quantidade deve ser maior que zero.")

        with sessao() as banco:
            if banco.get(ClienteModel, id_cliente) is None:
                raise ErroValidacao("Cliente não encontrado.")
            med = banco.get(MedicamentoModel, id_medicamento)
            if med is None:
                raise ErroValidacao("Medicamento não encontrado.")
            if med.quantidade < quantidade:
                raise ErroValidacao("Quantidade solicitada maior que o estoque disponível.")

            valor_total = (Decimal(quantidade) * med.preco).quantize(Decimal("0.01"))
            med.quantidade -= quantidade
            nova = VendaModel(
                cliente_id=id_cliente,
                medicamento_id=id_medicamento,
                quantidade=quantidade,
                valor_total=valor_total,
                data=datetime.now(),
                devolvida=False,
            )
            banco.add(nova)
            banco.flush()
            return (
                f"Venda registrada com sucesso! ID: {nova.id}. "
                f"Valor: R$ {valor_total:.2f}. Estoque atualizado."
            )

    def registrar_devolucao(self, id_venda: int) -> str:
        """Devolve os itens de uma venda ao estoque, uma única vez."""
        with sessao() as banco:
            venda = banco.get(VendaModel, id_venda)
            if venda is None:
                raise NaoEncontrado("Venda não encontrada.")
            if venda.devolvida or venda.quantidade <= 0:
                raise ErroValidacao("Esta venda já foi devolvida.")

            med = banco.get(MedicamentoModel, venda.medicamento_id)
            if med is None:
                raise ErroValidacao("Medicamento não encontrado (Não foi possível reverter estoque).")

            med.quantidade += venda.quantidade
            venda.devolvida = True
            venda.quantidade = 0
            venda.valor_total = Decimal("0.00")
            return f"Devolução registrada com sucesso para venda ID {id_venda}! Estoque atualizado."
