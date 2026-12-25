import os
import time
from contextlib import contextmanager

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker

from src.models import Base

DEFAULT_URL = "postgresql+psycopg://farmacia:farmacia@localhost:5432/farmacia"

engine = None
SessionLocal = None


def configurar_banco(url: str | None = None, tentativas: int | None = None):
    """Abre o banco e cria as tabelas se ainda não existirem."""
    url = url or os.environ.get("DATABASE_URL", DEFAULT_URL)
    if tentativas is None:
        tentativas = int(os.environ.get("DB_RETRIES", "1"))

    ultimo_erro = None
    for tentativa in range(tentativas):
        try:
            _criar_engine(url)
            with engine.connect() as conexao:
                conexao.execute(text("SELECT 1"))
            Base.metadata.create_all(engine)
            return
        except Exception as erro:
            ultimo_erro = erro
            fechar_banco()
            if tentativa == tentativas - 1:
                break
            time.sleep(1)
    raise ultimo_erro


def fechar_banco():
    global engine, SessionLocal
    if engine is not None:
        engine.dispose()
    engine = None
    SessionLocal = None


@contextmanager
def sessao():
    if SessionLocal is None:
        configurar_banco()
    banco = SessionLocal()
    try:
        yield banco
        banco.commit()
    except Exception:
        banco.rollback()
        raise
    finally:
        banco.close()


def _criar_engine(url: str):
    global engine, SessionLocal
    fechar_banco()
    argumentos = {"check_same_thread": False} if url.startswith("sqlite") else {}
    engine = create_engine(url, pool_pre_ping=True, connect_args=argumentos)
    if url.startswith("sqlite"):

        @event.listens_for(engine, "connect")
        def _ativar_chaves_estrangeiras(conexao, _registro):
            cursor = conexao.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
