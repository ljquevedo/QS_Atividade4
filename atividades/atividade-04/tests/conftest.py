import uuid

import pytest

from pages.home_page import HomePage
from pages.login_page import LoginPage

NOME_USUARIO_TESTE = "Leandro Teste"


@pytest.fixture
def usuario_novo():
    """Gera um e-mail único a cada execução para o cadastro não colidir."""
    sufixo = uuid.uuid4().hex[:8]
    return {
        "nome": NOME_USUARIO_TESTE,
        "email": f"leandro.qs.{sufixo}@teste.com",
        "senha": "teste123",
    }


@pytest.fixture
def pagina_inicial_logada(page, usuario_novo):
    """Cria uma conta pela interface e devolve a página inicial já logada.

    O LocalEats redireciona para login.html quem não está autenticado,
    então cada teste funcional começa criando a própria conta (testes independentes).
    """
    login = LoginPage(page)
    login.abrir()
    login.criar_conta(usuario_novo["nome"], usuario_novo["email"], usuario_novo["senha"])
    page.wait_for_url("**/index.html")
    home = HomePage(page)
    home.aguardar_carregamento()
    return home
