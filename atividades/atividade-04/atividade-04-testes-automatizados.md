# Atividade 4: Testes Automatizados do LocalEats

## 1. Identificação

| Campo | Informação |
|---|---|
| Unidade Curricular | Qualidade de Software |
| Turma | ADS5N26-2C |
| Projeto | LocalEats |
| Modalidade | Individual |
| Integrante | Leandro Quevedo (GitHub: @ljquevedo) |
| Sistema testado | https://local-eats-unisenac.vercel.app/ |

## 2. Estrutura entregue

```
atividade-04/
├── atividade-04-testes-automatizados.md
├── relatorio-pytest.txt
├── requirements.txt
├── pytest.ini
├── evidencias/                 # screenshots da execução (diferencial)
├── src/
│   ├── __init__.py
│   └── regras_localeats.py
├── pages/                      # Page Object Model (diferencial)
│   ├── __init__.py
│   ├── login_page.py
│   └── home_page.py
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_regras_localeats.py
    └── test_localeats.py
```

### Como executar

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest -v | Tee-Object -FilePath relatorio-pytest.txt
```

O `pytest.ini` adiciona `--screenshot=on --output=evidencias`, então cada teste funcional gera um screenshot na pasta `evidencias/`.

## 3. Identificação das responsabilidades

| ID | Integrante | Tipo | Comportamento verificado | Arquivo e função |
|---|---|---|---|---|
| TU01 | Leandro Quevedo | Unitário | Pedido abaixo de R$ 100,00 não recebe desconto | `tests/test_regras_localeats.py::test_pedido_abaixo_de_100_nao_recebe_desconto` |
| TU02 | Leandro Quevedo | Unitário | Pedido acima de R$ 100,00 recebe 10% de desconto | `tests/test_regras_localeats.py::test_pedido_acima_de_100_recebe_10_por_cento_de_desconto` |
| TU03 | Leandro Quevedo | Unitário | Limite exato de R$ 100,00 já recebe desconto (borda) | `tests/test_regras_localeats.py::test_pedido_de_exatamente_100_recebe_desconto` |
| TU04 | Leandro Quevedo | Unitário | Valor negativo gera `ValueError` (`pytest.raises`) | `tests/test_regras_localeats.py::test_valor_negativo_gera_value_error` |
| TU05 | Leandro Quevedo | Unitário | Valores próximos do limite e com centavos (`parametrize`, 4 casos) | `tests/test_regras_localeats.py::test_desconto_em_valores_proximos_do_limite` |
| TF01 | Leandro Quevedo | Funcional | Criar conta leva à página inicial com saudação ao usuário | `tests/test_localeats.py::test_criar_conta_redireciona_para_inicio_com_saudacao` |
| TF02 | Leandro Quevedo | Funcional | Filtro "Japonesa" exibe somente restaurantes japoneses | `tests/test_localeats.py::test_filtro_japonesa_exibe_somente_restaurantes_japoneses` |

## 4. Parte 1: Testes unitários e TDD

### Regra escolhida

**Regra 2: calcular o desconto do pedido** — função `calcular_desconto(valor_pedido)` em `src/regras_localeats.py`.

- pedidos abaixo de R$ 100,00 não recebem desconto;
- pedidos de R$ 100,00 ou mais recebem 10% de desconto;
- a função retorna o valor do desconto, não o valor final;
- valores negativos geram `ValueError`.

### TDD de Leandro Quevedo

**Regra escolhida:** Regra 2, `calcular_desconto(valor_pedido)`.

**Primeiro teste escrito:** `test_pedido_abaixo_de_100_nao_recebe_desconto` — verifica que `calcular_desconto(80)` retorna `0`.

**Por que o teste falhou inicialmente:** o arquivo `src/regras_localeats.py` ainda não tinha a função `calcular_desconto`, então o pytest parou na importação com `ImportError: cannot import name 'calcular_desconto'`. Era a falha esperada da etapa Red: o teste existia antes do comportamento.

**Implementação mínima realizada:** criei a função retornando `0` diretamente. Era o mínimo para o primeiro teste passar, mesmo sabendo que ainda não cobria a regra inteira.

**Segundo teste escrito:** `test_pedido_acima_de_100_recebe_10_por_cento_de_desconto` — verifica que `calcular_desconto(150)` retorna `15`. Ele falhou porque a função sempre devolvia `0`. Ajustei a implementação para comparar com R$ 100,00 e retornar `valor_pedido * 0.10` nesse caso. Depois acrescentei o teste de borda (100 → 10) e o de `ValueError` para valores negativos, que exigiu a verificação `if valor_pedido < 0: raise ValueError(...)`.

**Melhoria ou refatoração realizada:**

1. Ao escrever o teste parametrizado, o caso `249.90` falhou: o resultado foi `24.990000000000002` em vez de `24.99`, por causa da representação de ponto flutuante. A implementação passou a usar `round(valor_pedido * PERCENTUAL_DESCONTO, 2)`, já que o desconto é um valor em reais (duas casas decimais).
2. Os números "mágicos" `100` e `0.10` viraram as constantes `VALOR_MINIMO_PARA_DESCONTO` e `PERCENTUAL_DESCONTO`, deixando a regra legível e fácil de alterar.

### Diferenciais aplicados na Parte 1

- terceiro teste unitário para caso de borda (TU03, valor exato de R$ 100,00);
- `pytest.raises` para verificar a exceção (TU04);
- `pytest.mark.parametrize` com quatro casos próximos do limite (TU05);
- registro de uma falha encontrada e corrigida (arredondamento do ponto flutuante, descrito acima).

## 5. Parte 2: Testes funcionais com Playwright

### Exploração do sistema

Durante a exploração observei que o LocalEats **redireciona para `login.html` qualquer visitante sem sessão** (o `auth.js` verifica o `userId` no `localStorage`). Por isso, cada teste funcional começa criando uma conta nova pela interface, com e-mail único gerado por `uuid` na fixture `pagina_inicial_logada` (`tests/conftest.py`). Assim os testes são independentes: nenhum depende de um usuário existente nem da execução de outro teste.

Elementos reais encontrados e usados:

| Tela | Elemento | Locator usado |
|---|---|---|
| Login | Aba "Criar Conta" | `get_by_role("button", name="Criar Conta")` |
| Login | Campos Nome, E-mail e Senha do cadastro | `get_by_placeholder("Seu nome")`, `get_by_placeholder("novo@teste.com")`, `get_by_placeholder("Min. 3 caracteres")` |
| Login | Botão "Registrar" | `get_by_role("button", name="Registrar")` |
| Início | Título "Descubra sabores incríveis na sua cidade" | `get_by_role("heading", name=...)` |
| Início | Saudação "Olá, Leandro" no cabeçalho | `locator("#userBadge")` |
| Início | Botões de categoria (Todos, Italiana, Japonesa, Brasileira, Mexicana) | `get_by_role("button", name="Japonesa", exact=True)` |
| Início | Cards de restaurantes | `locator("#restaurantGrid .rest-card")` |

### TF01: criar conta

Fluxo: abrir `login.html` → clicar em "Criar Conta" → preencher nome, e-mail e senha → clicar em "Registrar".

Assertions:

1. a URL termina em `/index.html` (o sistema redirecionou para a página inicial);
2. o título "Descubra sabores incríveis na sua cidade" está visível;
3. o cabeçalho mostra "Olá, Leandro" (primeiro nome do usuário cadastrado).

### TF02: selecionar uma categoria (diferencial: segundo teste funcional)

Fluxo: entrar logado na página inicial → clicar no botão "Japonesa".

Assertions:

1. o botão "Japonesa" recebe a classe `active`;
2. pelo menos um card de restaurante é exibido;
3. nenhum card contém "Italiana";
4. todos os cards exibidos contêm "Japonesa".

O teste não fixa a quantidade de restaurantes nem os nomes ("Restaurante Sabor 1", etc.), porque são dados da base compartilhada e podem mudar. Ele verifica a regra observável do filtro.

### Esperas

Nenhum teste usa `time.sleep`. As esperas são feitas pelo próprio Playwright: `page.wait_for_url("**/index.html")` aguarda o redirecionamento após o cadastro, `HomePage.aguardar_carregamento()` espera o primeiro card de restaurante aparecer, e as assertions `expect(...)` repetem a verificação automaticamente até o elemento atingir o estado esperado (ou até o timeout).

### Falha encontrada e corrigida (TF02)

Em uma das execuções o TF02 falhou na primeira assertion: o botão "Japonesa" continuou só com a classe `filter-btn`, sem `active`. Nas execuções anteriores o mesmo teste tinha passado, então era uma falha intermitente.

Analisando o `app.js` do LocalEats, vi que, ao carregar a página inicial, ele primeiro espera a consulta do perfil do usuário (`await loadUserProfile()`) e só depois registra os eventos de clique dos botões de categoria. O teste clicava em "Japonesa" logo após o redirecionamento, às vezes antes desse registro, e o clique não tinha efeito.

A correção foi criar o método `aguardar_carregamento()` no Page Object `HomePage` e chamá-lo na fixture `pagina_inicial_logada`. Ele espera o primeiro card de restaurante ficar visível. Como a grade só é preenchida depois que os botões já estão com os eventos registrados, a partir desse ponto o filtro responde ao clique. A correção não usa `time.sleep`: a espera é por um resultado observável na tela.

### Diferenciais aplicados na Parte 2

- segundo teste funcional pelo mesmo integrante (TF02);
- Page Object Model (`pages/login_page.py` e `pages/home_page.py`);
- screenshot de cada execução (pasta `evidencias/`, via `--screenshot=on`);
- registro de uma falha encontrada e corrigida (espera pelo carregamento da página inicial, descrita acima).

### Cenário BDD (Gherkin)

```gherkin
Funcionalidade: Filtrar restaurantes por categoria
  Como cliente do LocalEats
  Quero filtrar os restaurantes por culinária
  Para encontrar rapidamente o tipo de comida que desejo

  Cenário: Selecionar a categoria Japonesa
    Dado que criei uma conta e estou na página inicial do LocalEats
    Quando clico no botão de categoria "Japonesa"
    Então o botão "Japonesa" deve ficar ativo
    E devem ser exibidos restaurantes
    E todos os restaurantes exibidos devem ser da culinária "Japonesa"
```

O cenário foi escrito em Gherkin como documentação do comportamento; a automação correspondente é o TF02 em pytest (sem pytest-bdd).

## 6. Explicação individual de um teste

**Teste explicado: TF02 — `test_filtro_japonesa_exibe_somente_restaurantes_japoneses`**

O teste recebe a fixture `pagina_inicial_logada`, que cria um usuário novo pela tela de cadastro e espera o redirecionamento para `index.html`. Com isso o teste já começa na página inicial, autenticado, sem depender de nenhum outro teste.

Em seguida o Page Object `HomePage` clica no botão "Japonesa", localizado por papel e nome acessível (`get_by_role("button", name="Japonesa", exact=True)`). O `exact=True` evita confundir o botão com outro elemento que contenha o mesmo texto.

As assertions verificam o resultado do ponto de vista do usuário: o botão fica destacado (classe `active`), a grade mostra restaurantes, nenhum card é da culinária Italiana e cada card exibido traz "Japonesa". Como a grade é recarregada por JavaScript depois do clique, as verificações usam `expect`, que espera o estado correto em vez de uma pausa fixa. Se o filtro deixasse passar restaurantes de outra culinária, a terceira ou a quarta assertion falharia.

## 7. Relatório da execução

O relatório está em `relatorio-pytest.txt`, gerado com:

```powershell
python -m pytest -v | Tee-Object -FilePath relatorio-pytest.txt
```

Ele lista os 10 testes coletados (8 unitários, contando os 4 casos parametrizados, e 2 funcionais) e o resumo final da execução.

**Resultado da última execução:** 10 testes aprovados e nenhum reprovado (`10 passed in 8.31s`), no Windows com Python 3.14 e Chromium.

## 8. Uso de inteligência artificial

**Ferramenta utilizada:** Claude, da Anthropic.

**Como a ferramenta foi utilizada:** usei o Claude como apoio em três momentos. Primeiro, para explorar o LocalEats e levantar os elementos reais das telas (botões, campos e textos), o que me mostrou que o sistema manda para a tela de login quem não está autenticado. Depois, para montar uma primeira versão da função `calcular_desconto`, dos testes unitários e dos testes com Playwright, já organizados com Page Object Model. Por último, para me ajudar a executar os testes no Windows, porque tive problemas no terminal: primeiro rodei o comando no Prompt de Comando, onde o `Tee-Object` não existe, e depois rodei o pytest dentro da pasta `C:\WINDOWS\system32`, o que fez ele procurar testes nas pastas do Windows e dar erro de acesso negado. Entendi que o comando precisa ser executado no PowerShell e dentro da pasta da atividade.

**Uma sugestão que precisou ser alterada ou rejeitada:** a primeira versão de `calcular_desconto` multiplicava o valor por `0.10` sem arredondar. No teste parametrizado, o pedido de R$ 249,90 retornou `24.990000000000002` em vez de `24.99`, por causa da forma como o computador guarda números decimais. Alterei a função para arredondar o desconto em duas casas, já que ele representa um valor em reais. Outra alteração veio de uma execução em que o TF02 falhou: o teste clicava no filtro antes de a página terminar de carregar, e a primeira versão não esperava por isso. Depois de ler o `app.js` do LocalEats, acrescentei a espera pelo primeiro card de restaurante antes do clique (detalhes na seção "Falha encontrada e corrigida"). Também deixei de lado a ideia de conferir no TF02 a quantidade exata de restaurantes japoneses (eram 5 durante a exploração), porque esse número depende da base de dados compartilhada da turma e deixaria o teste frágil. Preferi verificar a regra do filtro: todos os restaurantes exibidos precisam ser da culinária Japonesa.

**Como o código sugerido foi verificado:** executei todos os testes no PowerShell com `python -m pytest -v` e todos passaram (`10 passed`). Conferi no `relatorio-pytest.txt` que os nomes das funções são os mesmos da tabela de responsabilidades (TU01 a TU05, TF01 e TF02), olhei os screenshots gerados na pasta `evidencias/` e rodei os testes funcionais com `--headed` para ver o navegador fazendo o cadastro e clicando no filtro. Também comparei os locators com o que aparece de fato nas telas do LocalEats.
