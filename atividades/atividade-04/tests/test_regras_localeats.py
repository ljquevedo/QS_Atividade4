import pytest

from src.regras_localeats import calcular_desconto


# Responsável: Leandro Quevedo
def test_pedido_abaixo_de_100_nao_recebe_desconto():
    resultado = calcular_desconto(80)
    assert resultado == 0


# Responsável: Leandro Quevedo
def test_pedido_acima_de_100_recebe_10_por_cento_de_desconto():
    resultado = calcular_desconto(150)
    assert resultado == 15


# Responsável: Leandro Quevedo
def test_pedido_de_exatamente_100_recebe_desconto():
    # Caso de borda: o limite de R$ 100,00 já dá direito ao desconto.
    resultado = calcular_desconto(100)
    assert resultado == 10


# Responsável: Leandro Quevedo
def test_valor_negativo_gera_value_error():
    with pytest.raises(ValueError):
        calcular_desconto(-10)


# Responsável: Leandro Quevedo
@pytest.mark.parametrize(
    "valor_pedido, desconto_esperado",
    [
        (0, 0),          # pedido zerado
        (99.99, 0),      # um centavo abaixo do limite
        (100.01, 10.0),  # um centavo acima do limite (10.001 arredondado)
        (249.90, 24.99), # valor com centavos
    ],
)
def test_desconto_em_valores_proximos_do_limite(valor_pedido, desconto_esperado):
    assert calcular_desconto(valor_pedido) == desconto_esperado
