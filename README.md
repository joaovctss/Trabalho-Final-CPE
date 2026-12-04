# Comparador de Escolas Públicas do Brasil (IDEB & Infraestrutura)

**Autor:** João Victor De Sousa Santos  
**Disciplina:** Computação para Engenharia (CPE) — 2º Semestre de 2026  

## 1. Descrição do Projeto

O **Comparador de Escolas Públicas** é uma aplicação web desenvolvida em Python com Flask que resolve a dificuldade de consultar, em uma única tela, o desempenho acadêmico (nota do IDEB) e as condições físicas reais das escolas públicas brasileiras.

* **Entrada (Recebe):** Arquivos CSV no padrão oficial dos Dados Abertos do INEP (`microdados_censo.csv` e `ideb_escolas.csv`) e a sigla do estado (UF) clicada pelo usuário no mapa interativo.
* **Processamento:** Utiliza o `pandas` exclusivamente na leitura inicial para converter os arquivos CSV em listas de dicionários Python. Todo o cruzamento pelo código INEP da escola, filtragem de instituições públicas ativas, cálculo do índice de infraestrutura (13 indicadores) e ordenação do Top 10 são executados em Python puro (`dict`, `list` e `sorted`).
* **Saída (Apresenta):** Uma interface web com mapa clicável do Brasil (malha vetorial do IBGE) que consulta a rota REST `/api/ranking/<uf>` e exibe o Top 10 do estado escolhido, especificando nota do IDEB, percentual de infraestrutura e cada recurso físico (ar-condicionado e quantidade de salas climatizadas, biblioteca, TVs, quadra, laboratórios, internet, refeitório, auditório, acessibilidade e água potável).

## 2. Requisitos de Instalação e Estrutura

* **Linguagem:** Python 3.14 (compatível com Python 3.10+)
* **Ferramentas necessárias:** Git instalado na máquina e acesso à internet para carregar o mapa SVG via API pública do IBGE (caso esteja offline, a grade de botões com as 27 UFs continua funcionando normalmente).
* **Bibliotecas Python externas:** `Flask` e `pandas` (listadas em `requirements.txt`). Módulos da biblioteca padrão como `os`, `csv` e `random` são nativos do Python e não precisam ser instalados via `pip`.
* **Sistemas operacionais testados:** Windows (Prompt de Comando / PowerShell) e compatível com Linux/macOS.
* **Arquivos e pastas principais:**
  * `app.py`: Arquivo principal que inicia o servidor Flask e expõe a página inicial e a API `/api/ranking/<uf>`.
  * `dados_inep.py`: Módulo responsável por carregar os CSVs para dicionários e executar todo o cruzamento e ranking em Python puro.
  * `gerar_base_teste.py`: Script auxiliar que gera a base de exemplo pronta para execução imediata.
  * `dados/`: Pasta contendo `microdados_censo.csv` e `ideb_escolas.csv`.
  * `templates/index.html`: Interface visual com mapa interativo e painel de filtros.

## 3. Clonagem do Repositório

Abra o terminal e execute os comandos abaixo para baixar o projeto e entrar na pasta criada:

```bash
git clone [https://github.com/joaovctss/Trabalho-Final-CPE.git](https://github.com/joaovctss/Trabalho-Final-CPE.git)
cd Trabalho-Final-CPE
```

## 4. Criação do Ambiente Virtual e Instalação

### No Windows (Prompt de Comando — CMD)

```bat
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

### No macOS ou Linux (Bash / Zsh)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 5. Execução e Exemplo de Uso

Com o ambiente virtual ativado, inicie a aplicação executando o arquivo principal:

```bash
python app.py
```

Após iniciar o servidor, abra o navegador no seguinte endereço:

* **Interface Web:** `http://127.0.0.1:5000`
* **Exemplo de endpoint da API:** `http://127.0.0.1:5000/api/ranking/DF`

**Exemplo de uso e resultado esperado:**  
Ao abrir `http://127.0.0.1:5000`, o sistema carrega automaticamente o **Top 10 Escolas Públicas do Distrito Federal (Brasília)**, exibindo em primeiro lugar a **EC 308 SUL (IDEB 7.4, Infraestrutura 84.6%)** com 14 salas climatizadas, 10 TVs, biblioteca, sala de leitura, quadra, internet, banda larga, refeitório, acessibilidade e água potável. Ao clicar em outro estado no mapa (como `SP` ou `MG`), a página consulta `/api/ranking/<uf>` sem recarregar e atualiza os cartões e filtros instantaneamente.

## 6. Arquivos de Dados e Configurações

O repositório já inclui na pasta `dados/` os arquivos `microdados_censo.csv` e `ideb_escolas.csv` prontos para execução imediata (gerados via `python gerar_base_teste.py` com dados reais do DF e amostras dos demais estados).

Caso deseje utilizar os microdados completos do Brasil inteiro:
1. Baixe os arquivos oficiais no portal de **Dados Abertos do INEP** (Censo Escolar e Planilha de Resultados do IDEB por Escola).
2. Salve ambos no formato CSV separado por ponto e vírgula (`;`) e codificação `latin-1`.
3. Substitua os arquivos dentro de `dados/` mantendo os mesmos nomes `microdados_censo.csv` e `ideb_escolas.csv`.

Não há necessidade de chaves de API ou variáveis de ambiente para rodar o projeto.

## 7. Registro de Verificação

* **Sistema Operacional testado:** Windows (Terminal CMD)
* **Versão do Python utilizada:** Python 3.14
* **Teste realizado:** Repositório `Trabalho-Final-CPE` clonado em diretório limpo, ambiente `.venv` criado do zero, dependências instaladas via `requirements.txt` e servidor iniciado com `python app.py`, validando a consulta para `DF` e demais estados no navegador.