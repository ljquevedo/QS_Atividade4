from playwright.sync_api import Page, expect


class HomePage:
    """Page Object da página inicial (index.html)."""

    def __init__(self, page: Page):
        self.page = page
        self.titulo = page.get_by_role(
            "heading", name="Descubra sabores incríveis na sua cidade"
        )
        self.saudacao_usuario = page.locator("#userBadge")
        self.cards_restaurantes = page.locator("#restaurantGrid .rest-card")

    def aguardar_carregamento(self):
        # O app.js só liga os botões de categoria depois de consultar o perfil
        # do usuário; a grade de restaurantes aparece logo depois disso.
        # Esperar o primeiro card garante que os filtros já respondem ao clique.
        expect(self.cards_restaurantes.first).to_be_visible()

    def botao_categoria(self, nome):
        return self.page.get_by_role("button", name=nome, exact=True)

    def selecionar_categoria(self, nome):
        self.botao_categoria(nome).click()
