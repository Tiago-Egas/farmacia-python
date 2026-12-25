import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.cliente import Cliente
from src.database import configurar_banco, fechar_banco
from src.erros import ErroValidacao, NaoEncontrado
from src.funcionario import Funcionario
from src.medicamento import Medicamento
from src.vendas import Venda


@asynccontextmanager
async def _ciclo_de_vida(_app: FastAPI):
    configurar_banco()
    yield
    fechar_banco()


app = FastAPI(title="Farmácia", lifespan=_ciclo_de_vida)

_origens = [origem.strip() for origem in os.environ.get("CORS_ORIGINS", "*").split(",") if origem.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origens,
    allow_methods=["*"],
    allow_headers=["*"],
)


class MedicamentoEntrada(BaseModel):
    nome: str
    quantidade: int
    preco: float


class MedicamentoEdicao(BaseModel):
    nome: str | None = None
    quantidade: int | None = None
    preco: float | None = None


class ClienteEntrada(BaseModel):
    nome: str
    telefone: str
    email: str | None = None


class ClienteEdicao(BaseModel):
    nome: str | None = None
    telefone: str | None = None
    email: str | None = None


class FuncionarioEntrada(BaseModel):
    nome: str
    matricula: str


class FuncionarioEdicao(BaseModel):
    nome: str | None = None
    matricula: str | None = None


class VendaEntrada(BaseModel):
    cliente_id: int = Field(gt=0)
    medicamento_id: int = Field(gt=0)
    quantidade: int


def _executar(acao):
    try:
        return {"mensagem": acao()}
    except NaoEncontrado as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro
    except ErroValidacao as erro:
        raise HTTPException(status_code=400, detail=str(erro)) from erro


@app.get("/api/saude")
def saude():
    return {"status": "ok"}


@app.get("/api/medicamentos")
def listar_medicamentos():
    return Medicamento().medicamentos


@app.post("/api/medicamentos", status_code=201)
def criar_medicamento(dados: MedicamentoEntrada):
    return _executar(lambda: Medicamento().adicionar(dados.nome, dados.quantidade, dados.preco))


@app.put("/api/medicamentos/{id_medicamento}")
def editar_medicamento(id_medicamento: int, dados: MedicamentoEdicao):
    return _executar(
        lambda: Medicamento().atualizar(id_medicamento, dados.nome, dados.quantidade, dados.preco)
    )


@app.delete("/api/medicamentos/{id_medicamento}")
def remover_medicamento(id_medicamento: int):
    return _executar(lambda: Medicamento().excluir(id_medicamento))


@app.get("/api/clientes")
def listar_clientes():
    return Cliente().clientes


@app.post("/api/clientes", status_code=201)
def criar_cliente(dados: ClienteEntrada):
    return _executar(lambda: Cliente().adicionar(dados.nome, dados.telefone, dados.email or ""))


@app.put("/api/clientes/{id_cliente}")
def editar_cliente(id_cliente: int, dados: ClienteEdicao):
    return _executar(lambda: Cliente().atualizar(id_cliente, dados.nome, dados.telefone, dados.email))


@app.delete("/api/clientes/{id_cliente}")
def remover_cliente(id_cliente: int):
    return _executar(lambda: Cliente().excluir(id_cliente))


@app.get("/api/funcionarios")
def listar_funcionarios():
    return Funcionario().funcionarios


@app.post("/api/funcionarios", status_code=201)
def criar_funcionario(dados: FuncionarioEntrada):
    return _executar(lambda: Funcionario().adicionar(dados.nome, dados.matricula))


@app.put("/api/funcionarios/{id_funcionario}")
def editar_funcionario(id_funcionario: int, dados: FuncionarioEdicao):
    return _executar(lambda: Funcionario().atualizar(id_funcionario, dados.nome, dados.matricula))


@app.delete("/api/funcionarios/{id_funcionario}")
def remover_funcionario(id_funcionario: int):
    return _executar(lambda: Funcionario().excluir(id_funcionario))


@app.get("/api/vendas")
def listar_vendas():
    return Venda().vendas


@app.post("/api/vendas", status_code=201)
def criar_venda(dados: VendaEntrada):
    return _executar(lambda: Venda().registrar_venda(dados.cliente_id, dados.medicamento_id, dados.quantidade))


@app.post("/api/vendas/{id_venda}/devolucao")
def devolver_venda(id_venda: int):
    return _executar(lambda: Venda().registrar_devolucao(id_venda))
