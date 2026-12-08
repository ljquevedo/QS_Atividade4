from playwright.sync_api import Page

BASE_URL = "https://local-eats-unisenac.vercel.app/static"


class LoginPage:
    """Page Object da tela de login/cadastro (login.html)."""

    def __init__(self, page: Page):
        self.page = page
        self.aba_criar_conta = page.get_by_role("button", name="Criar Conta")
        self.campo_nome = page.get_by_placeholder("Seu nome")
        self.campo_email = page.get_by_placeholder("novo@teste.com")
        self.campo_senha = page.get_by_placeholder("Min. 3 caracteres")
        self.botao_registrar = page.get_by_role("button", name="Registrar")

    def abrir(self):
        self.page.goto(f"{BASE_URL}/login.html")

    def criar_conta(self, nome, email, senha):
        self.aba_criar_conta.click()
        self.campo_nome.fill(nome)
        self.campo_email.fill(email)
        self.campo_senha.fill(senha)
        self.botao_registrar.click()
