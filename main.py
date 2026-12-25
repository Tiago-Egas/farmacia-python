from src.cliente import Cliente
from src.database import configurar_banco
from src.erros import ErroValidacao, NaoEncontrado
from src.funcionario import Funcionario
from src.medicamento import Medicamento
from src.vendas import Venda


def _executar(acao):
    try:
        print(acao())
    except (ErroValidacao, NaoEncontrado) as erro:
        print(f"Erro: {erro}")

def main():
    try:
        configurar_banco()
    except Exception as erro:
        print(f"Erro: não foi possível conectar ao banco de dados. {erro}")
        return

    medicamentos_manager = Medicamento()
    clientes_manager = Cliente()
    funcionarios_manager = Funcionario()
    vendas_manager = Venda()

    print("==========================================")
    print("  SISTEMA DE FARMÁCIA (OOP/CLI)          ")
    print("==========================================")

    while True:
        print("\n[MENU PRINCIPAL]")
        print("1. Medicamentos (Estoque)")
        print("2. Funcionários (RH)")
        print("3. Clientes (Cadastro)")
        print("4. Vendas (Transações)")
        print("5. Sair")
        
        escolha = input("Escolha uma opção: ").lower()

        if escolha == '1':
            menu_medicamento(medicamentos_manager)
        
        elif escolha == '2':
            menu_funcionario(funcionarios_manager)
            
        elif escolha == '3':
            menu_cliente(clientes_manager)
            
        elif escolha == '4':
            menu_vendas(vendas_manager)
        
        elif escolha == '5':
            print("Saindo do sistema. Até logo!")
            break
            
        else:
            print("Opção inválida. Tente novamente.")


def menu_medicamento(m_manager: Medicamento):
    """Lógica do menu de Medicamentos."""
    while True:
        print("\n[MENU MEDICAMENTOS]")
        print("1. Adicionar Medicamento")
        print("2. Listar Medicamentos")
        print("3. Atualizar Medicamento")
        print("4. Excluir Medicamento")
        print("5. Voltar")
        
        op = input("Escolha uma opção: ").lower()
        
        if op == '1':
            print("\n--- Cadastro de Medicamento ---")
            nome = input("Nome do medicamento: ")
            try:
                quantidade = int(input("Quantidade inicial: "))
                preco = float(input("Preço unitário (R$): "))
                _executar(lambda: m_manager.adicionar(nome, quantidade, preco))
            except ValueError:
                print("Erro: Quantidade e preço devem ser números válidos.")

        elif op == '2':
            _executar(m_manager.listar)
        
        elif op == '3':
            try:
                id_atualizar = int(input("Digite o ID do medicamento a atualizar: "))
                print("\n--- Atualizar Medicamento ---")
                
                novo_nome = input("Novo nome (Deixe em branco para manter): ")
                novo_quantidade = input("Nova quantidade (Deixe em branco para manter): ")
                novo_preco = input("Novo preço (Deixe em branco para manter): ")

                nome = novo_nome.strip() if novo_nome.strip() else None
                quantidade = _opcional_int(novo_quantidade)
                preco = _opcional_float(novo_preco)

                _executar(lambda: m_manager.atualizar(id_atualizar, nome, quantidade, preco))
            except ValueError:
                print("Erro: ID, quantidade ou preço inválido.")

        elif op == '4':
            try:
                id_excluir = int(input("Digite o ID do medicamento a excluir: "))
                _executar(lambda: m_manager.excluir(id_excluir))
            except ValueError:
                print("Erro: ID inválido.")

        elif op == '5':
            break
        else:
            print("Opção inválida.")

def menu_cliente(c_manager: Cliente):
    """Lógica do menu de Clientes."""
    while True:
        print("\n[MENU CLIENTES]")
        print("1. Adicionar Cliente")
        print("2. Listar Clientes")
        print("3. Atualizar Cliente")
        print("4. Excluir Cliente")
        print("5. Voltar")
        
        op = input("Escolha uma opção: ").lower()

        if op == '1':
            print("\n--- Cadastro de Cliente ---")
            nome = input("Nome do cliente: ")
            telefone = input("Telefone: ")
            email = input("Email (opcional): ")
            _executar(lambda: c_manager.adicionar(nome, telefone, email))

        elif op == '2':
            _executar(c_manager.listar)
        
        elif op == '3':
            try:
                id_atualizar = int(input("Digite o ID do cliente a atualizar: "))
                print("\n--- Atualizar Cliente ---")
                
                novo_nome = input("Novo nome (Deixe em branco para manter): ")
                novo_telefone = input("Novo telefone (Deixe em branco para manter): ")
                novo_email = input("Novo email (Deixe em branco para manter): ")

                # Coleta os parâmetros
                nome = novo_nome if novo_nome else None
                telefone = novo_telefone if novo_telefone else None
                email = novo_email if novo_email else None

                _executar(lambda: c_manager.atualizar(id_atualizar, nome, telefone, email))
            except ValueError:
                print("Erro: ID inválido.")

        elif op == '4':
            try:
                id_excluir = int(input("Digite o ID do cliente a excluir: "))
                _executar(lambda: c_manager.excluir(id_excluir))
            except ValueError:
                print("Erro: ID inválido.")

        elif op == '5':
            break
        else:
            print("Opção inválida.")


def menu_funcionario(f_manager: Funcionario):
    """Lógica do menu de Funcionários."""
    while True:
        print("\n[MENU FUNCIONÁRIOS]")
        print("1. Adicionar Funcionário")
        print("2. Listar Funcionários")
        print("3. Atualizar Funcionário")
        print("4. Excluir Funcionário")
        print("5. Voltar")
        
        op = input("Escolha uma opção: ").lower()

        if op == '1':
            print("\n--- Cadastro de Funcionário ---")
            nome = input("Nome do funcionário: ")
            matricula = input("Matrícula: ")
            _executar(lambda: f_manager.adicionar(nome, matricula))

        elif op == '2':
            _executar(f_manager.listar)
        
        elif op == '3':
            try:
                id_atualizar = int(input("Digite o ID do funcionário a atualizar: "))
                print("\n--- Atualizar Funcionário ---")
                
                novo_nome = input("Novo nome (Deixe em branco para manter): ")
                nova_matricula = input("Nova matrícula (Deixe em branco para manter): ")

                nome = novo_nome if novo_nome else None
                matricula = nova_matricula if nova_matricula else None

                _executar(lambda: f_manager.atualizar(id_atualizar, nome, matricula))
            except ValueError:
                print("Erro: ID inválido.")

        elif op == '4':
            try:
                id_excluir = int(input("Digite o ID do funcionário a excluir: "))
                _executar(lambda: f_manager.excluir(id_excluir))
            except ValueError:
                print("Erro: ID inválido.")

        elif op == '5':
            break
        else:
            print("Opção inválida.")


def menu_vendas(v_manager: Venda):
    """Lógica do menu de Vendas."""
    while True:
        print("\n[MENU VENDAS]")
        print("1. Registrar Venda")
        print("2. Registrar Devolução")
        print("3. Listar Vendas")
        print("4. Voltar")
        
        op = input("Escolha uma opção: ").lower()

        if op == '1':
            print("\n--- Registrar Venda ---")
            try:
                id_cliente = int(input("ID do cliente: "))
                id_medicamento = int(input("ID do medicamento: "))
                quantidade = int(input("Quantidade: "))
                _executar(lambda: v_manager.registrar_venda(id_cliente, id_medicamento, quantidade))
            except ValueError:
                print("Erro: ID ou quantidade inválida.")

        elif op == '2':
            print("\n--- Registrar Devolução ---")
            try:
                id_venda = int(input("ID da venda que será devolvida: "))
                _executar(lambda: v_manager.registrar_devolucao(id_venda))
            except ValueError:
                print("Erro: ID de venda inválido.")

        elif op == '3':
            _executar(v_manager.listar)

        elif op == '4':
            break
        else:
            print("Opção inválida.")


def _opcional_int(valor: str):
    """Converte um inteiro opcional. Vazio mantém o valor atual."""
    valor = valor.strip()
    if not valor:
        return None
    return int(valor)


def _opcional_float(valor: str):
    """Converte um decimal opcional, aceitando vírgula ou ponto."""
    valor = valor.strip().replace(",", ".")
    if not valor:
        return None
    return float(valor)


if __name__ == "__main__":
    main()
