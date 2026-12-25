class ErroValidacao(Exception):
    """Dados recusados pela regra do negócio."""

class NaoEncontrado(Exception):
    """Registro pedido não existe."""

class CpfDuplicadoErro(ErroValidacao):
    """CPF já cadastrado para outro cliente."""

class MedicamentoVencidoErro(ErroValidacao):
    """Tentativa de cadastrar medicamento vencido."""
