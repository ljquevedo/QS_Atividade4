import re

from playwright.sync_api import expect


# Responsável: Leandro Quevedo
def test_criar_conta_redireciona_para_inicio_com_saudacao(pagina_inicial_logada):
    home = pagina_inicial_logada

    # Assertion 1: depois do cadastro o sistema leva para a página inicial
    expect(home.page).to_have_url(re.compile(r"/index\.html$"))
    # Assertion 2: o título principal da página inicial está visível
    expect(home.titulo).to_be_visible()
    # Assertion 3: o cabeçalho cumprimenta o usuário pelo primeiro nome
    expect(home.saudacao_usuario).to_contain_text("Olá, Leandro")


# Responsável: Leandro Quevedo
def test_filtro_japonesa_exibe_somente_restaurantes_japoneses(pagina_inicial_logada):
    home = pagina_inicial_logada

    home.selecionar_categoria("Japonesa")

    # Assertion 1: o botão da categoria fica marcado como ativo
    expect(home.botao_categoria("Japonesa")).to_have_class(re.compile(r"\bactive\b"))
    # Assertion 2: a lista carrega pelo menos um restaurante
    expect(home.cards_restaurantes.first).to_be_visible()
    # Assertion 3: nenhum restaurante de outra culinária aparece na lista
    expect(home.cards_restaurantes.filter(has_text="Italiana")).to_have_count(0)
    # Assertion 4: todos os cards exibidos são da culinária Japonesa
    for card in home.cards_restaurantes.all():
        expect(card).to_contain_text("Japonesa")
