# Converta AI

**Previsor de conversão em marketing digital.**

O empresário envia a planilha de uma campanha (CSV ou Excel) e o Converta AI estima quais clientes têm risco de **não comprar**. Ele mostra os sinais de comportamento que explicam esse risco e dá recomendações práticas. Também é possível comparar duas campanhas e descobrir em qual vale a pena investir mais esforço.

Projeto integrado das disciplinas de **IA e Data Science** e **Testes de Software**, do curso de Análise e Desenvolvimento de Sistemas (4º período).

---

## Sumário

1. [O que o sistema faz](#1-o-que-o-sistema-faz)
2. [Como funciona por dentro](#2-como-funciona-por-dentro)
3. [Estrutura do repositório](#3-estrutura-do-repositório)
4. [Requisitos](#4-requisitos)
5. [Instalação](#5-instalação)
6. [Como executar o sistema](#6-como-executar-o-sistema)
7. [A planilha de entrada](#7-a-planilha-de-entrada)
8. [API (backend)](#8-api-backend)
9. [Modelo de IA](#9-modelo-de-ia)
10. [Testes](#10-testes)
11. [Problemas comuns](#11-problemas-comuns)
12. [Tecnologias](#12-tecnologias)

---

## 1. O que o sistema faz

O site tem dois fluxos.

**Corrigir campanha.** O usuário envia **uma** planilha e recebe:

- quantos clientes foram analisados e quantos estão **em risco** de não converter;
- o **nível de risco** da campanha: baixo (abaixo de 20%), moderado (de 20% a 35%) ou alto (acima de 35%);
- o **investimento em risco**, ou seja, quanto de verba foi gasto com clientes que provavelmente não vão comprar;
- os **principais sinais**: comportamentos em que os clientes em risco ficam abaixo de quem compra (e-mails abertos, tempo no site, cliques etc.), cada um com uma dica de correção;
- o risco separado **por canal** (Email, PPC, SEO...) e **por tipo de campanha**.

**Comparar campanhas.** O usuário envia **duas** planilhas (A e B) e o sistema diz em qual alocar mais esforço, que é a de menor percentual de clientes em risco. Se a diferença for menor que 2 pontos percentuais, o resultado é **empate técnico**.

O site também oferece **modelos de planilha** prontos para baixar, com e sem aba de instruções.

---

## 2. Como funciona por dentro

```
 Planilha (.csv / .xlsx)
        │
        ▼
 ┌──────────────────┐   HTTP (POST)   ┌─────────────────────────────────────┐
 │  Frontend        │ ──────────────► │  Backend (FastAPI)                  │
 │  React + Vite    │                 │  1. lê e valida a planilha          │
 │  localhost:5173  │ ◄────────────── │  2. prepara os dados (One-Hot)      │
 └──────────────────┘      JSON       │  3. modelo SVM prevê o risco        │
                                      │  4. monta resumo, sinais e dicas    │
                                      │  localhost:8000                     │
                                      └──────────────┬──────────────────────┘
                                                     │ carrega
                                                     ▼
                                      ia/dados_preparados/modelo_final.pkl
```

---

## 3. Estrutura do repositório

```
converta-ai/
├── backend/                      # API em FastAPI
│   ├── app.py                    # validação, preparo dos dados, predição e rotas
│   ├── requirements.txt          # dependências do backend (versões fixadas)
│   └── tests/                    # testes unitários e de integração (pytest)
│       ├── conftest.py
│       ├── test_unitarios.py
│       ├── test_integracao.py
│       └── test_integracao_http.py
├── frontend/                     # site em React + TypeScript + Vite
│   ├── public/                   # modelos de planilha para download
│   └── src/
│       ├── pages/                # Home, CorrectCampaign, CompareCampaign, Results, CompareResults
│       └── services/api.ts       # chamadas à API
├── ia/                           # parte de IA e Data Science
│   ├── dados/                    # base original (8.000 clientes)
│   ├── dados_preparados/         # conjuntos de treino/validação/teste e modelo treinado
│   ├── exemplos/                 # campanha_A.csv e campanha_B.csv para testar
│   ├── notebooks/MKD.ipynb       # análise exploratória, preparação e treino dos modelos
│   └── scripts/gerar_exemplos.py # gera as planilhas de exemplo
├── e2e/                          # testes de sistema (Selenium)
│   ├── conftest.py               # abre o Chrome, confere se API e site estão no ar, tira os prints
│   ├── test_sistema.py
│   └── evidencias/               # capturas de tela geradas pelos testes
├── docs/
│   └── cobertura.png             # print do relatório de cobertura
├── DEFEITOS.md                   # registro de defeitos encontrados
└── README.md
```

---

## 4. Requisitos

| Ferramenta | Versão | Para quê |
|---|---|---|
| **Python** | **3.13** | backend, IA e testes |
| Node.js + npm | 20 ou mais novo | frontend |
| Google Chrome | atual | testes de sistema |

> ⚠️ **Importante:** o modelo foi treinado com **`scikit-learn==1.6.1`** e **`imbalanced-learn==0.13.0`**. Com outra versão, o arquivo `modelo_final.pkl` não abre e a API não sobe. Sempre instale pelo `requirements.txt`, que já fixa essas versões. Veja a [seção 11](#11-problemas-comuns) e o DEF-02 em `DEFEITOS.md`.

No Windows, os comandos usam `py -3.13`. No Linux/Mac, troque por `python3.13`.

---

## 5. Instalação

Faça uma única vez.

**Backend.** Na pasta `backend`:

```bash
py -3.13 -m pip install -r requirements.txt
```

Para conferir se a versão do scikit-learn ficou certa (deve aparecer `1.6.1`):

```bash
py -3.13 -c "import sklearn; print(sklearn.__version__)"
```

**Frontend.** Na pasta `frontend`:

```bash
npm install
```

---

## 6. Como executar o sistema

São necessários **dois terminais abertos ao mesmo tempo**.

**Terminal 1: API.** Na pasta `backend`:

```bash
py -3.13 -m uvicorn app:app --port 8000 --reload
```

A API está no ar quando aparece `Application startup complete`. Para conferir, abra http://localhost:8000. A documentação interativa fica em http://localhost:8000/docs.

**Terminal 2: site.** Na pasta `frontend`:

```bash
npm run dev
```

Abra **http://localhost:5173** no navegador.

> O site precisa rodar na porta **5173**, a única liberada no CORS da API. Se a API não estiver ligada, o site mostra: *"Não foi possível conectar à API. Verifique se o backend está rodando."*

**Teste rápido:** em "Corrigir campanha", envie `ia/exemplos/campanha_A.csv`. Em "Comparar campanhas", envie `campanha_A.csv` e `campanha_B.csv`.

---

## 7. A planilha de entrada

- **Formatos aceitos:** `.csv` (separador vírgula ou ponto e vírgula) e `.xlsx`. No Excel, o sistema usa a aba que tiver a coluna `Age`, então a aba de instruções do modelo é ignorada.
- Números aceitam vírgula decimal (padrão brasileiro).
- Uma linha com número inválido é **descartada**. As demais são analisadas.
- A planilha precisa ter pelo menos **1 linha válida**.

**Colunas obrigatórias (15):**

| Tipo | Colunas |
|---|---|
| Numéricas | `Age`, `Income`, `AdSpend`, `ClickThroughRate`, `WebsiteVisits`, `PagesPerVisit`, `TimeOnSite`, `SocialShares`, `EmailOpens`, `EmailClicks`, `PreviousPurchases`, `LoyaltyPoints` |
| Categóricas | `Gender`: `Female`, `Male` |
| | `CampaignChannel`: `Email`, `PPC`, `Referral`, `SEO`, `Social Media` |
| | `CampaignType`: `Awareness`, `Consideration`, `Conversion`, `Retention` |

**Erros tratados.** A API responde 400 com mensagem explicativa para:

- formato de arquivo não suportado (ex.: PDF);
- arquivo que não pode ser lido;
- colunas faltando;
- categoria fora da lista;
- nenhuma linha válida.

---

## 8. API (backend)

| Método | Rota | O que faz |
|---|---|---|
| GET | `/` | Status da API e lista de colunas esperadas |
| POST | `/analisar` | Recebe `arquivo` (1 planilha) e devolve o diagnóstico da campanha |
| POST | `/comparar` | Recebe `campanha_a` e `campanha_b` e diz em qual alocar esforço |
| GET | `/modelo-planilha` | Baixa um CSV modelo com as colunas certas |

Principais campos da resposta de `/analisar`:

- `resumo`: `clientes_analisados`, `em_risco`, `fora_de_risco`, `pct_risco`, `nivel`, `risco_medio`, `investimento_em_risco`
- `sinais` e `principais_sinais`: comportamento, média dos clientes em risco, média de quem compra, diferença em % e dica
- `recomendacoes`
- `por_canal` e `por_tipo`

A resposta de `/comparar` traz a análise das duas campanhas, mais `melhor` (`"A"`, `"B"` ou `null` em caso de empate), `diferenca_pp` e `mensagem`.

---

## 9. Modelo de IA

Todo o processo está no notebook `ia/notebooks/MKD.ipynb`.

- **Base:** *Digital Marketing Campaign Dataset*, com 8.000 clientes e 20 colunas. Não tem dados ausentes nem linhas duplicadas.
- **Alvo:** a variável `Conversion` foi **invertida**. A classe 1 passou a ser "**não converteu**", que é a classe rara (12,35%) e a que interessa ao empresário.
- **Colunas removidas:** `CustomerID`, `ConversionRate`, `AdvertisingPlatform` e `AdvertisingTool`. São identificador, vazamento de informação ou valor constante.
- **Preparação:** One-Hot Encoding nas categóricas, padronização (StandardScaler) e balanceamento das classes no treino.
- **Divisão:** treino 70%, validação 15% e teste 15%.
- **Modelos comparados:** cinco modelos com validação cruzada estratificada de 5 folds, além de uma rede neural MLP. O **SVM** (`C=1`, `gamma=0.02`) teve o melhor F1.
- **Resultado no conjunto de teste:**

| Métrica | Valor |
|---|---|
| Recall (não converteu) | 0,682 |
| Precisão | 0,351 |
| F1 | 0,463 |
| F1 macro | 0,672 |
| ROC AUC | 0,794 |
| Acurácia | 0,805 |

O grupo priorizou o **recall**. Para o empresário, deixar de avisar sobre um cliente em risco (falso negativo) custa mais caro que um alerta a mais (falso positivo).

O modelo final é um pipeline (escalonamento + SVM) salvo em `ia/dados_preparados/modelo_final.pkl`. As informações dele ficam em `modelo_info.json`.

---

## 10. Testes

### 10.1 Instalar as dependências de teste (uma vez)

```bash
cd backend
py -3.13 -m pip install -r requirements.txt pytest httpx pytest-cov
py -3.13 -m pip install -r ../e2e/requirements-e2e.txt
```

### 10.2 Testes unitários e de integração (na pasta `backend`)

Não precisam da API nem do site ligados.

```bash
py -3.13 -m pytest tests/test_unitarios.py -v
py -3.13 -m pytest tests/test_integracao.py tests/test_integracao_http.py -v
```

### 10.3 Cobertura (na pasta `backend`)

```bash
py -3.13 -m pytest tests --cov=app --cov-report=term-missing --cov-report=html
```

Resultado atual: **51 testes passando e 99% de cobertura do `app.py`**. A única linha não coberta (53) é um aviso que só aparece se o modelo tiver uma coluna que a API não conhece, o que não acontece com o modelo atual. O relatório completo fica em `backend/htmlcov/index.html` e o print dele está em [`docs/cobertura.png`](docs/cobertura.png).

![Relatório de cobertura](docs/cobertura.png)

### 10.4 Testes de sistema (Selenium, na raiz do projeto)

Antes, ligue a API e o site, cada um em um terminal (veja a [seção 6](#6-como-executar-o-sistema)). Depois:

```bash
py -3.13 -m pytest e2e -v --junitxml=resultado_e2e.xml
```

O Chrome abre sozinho e as capturas de tela são salvas em `e2e/evidencias/`. São **16 cenários (19 execuções)** e a execução leva cerca de 2 minutos. Para rodar sem abrir a janela do navegador, defina `$env:HEADLESS=1` antes do comando.

| Cenário exigido | Casos |
|---|---|
| Página inicial e navegação | CT-S01, CT-S02, CT-S03, CT-S04 |
| Caminho feliz | CT-S05 (analisar), CT-S06 (comparar), CT-S10 (Excel com aba de instruções) |
| Entrada inválida | CT-S07 (formato), CT-S08 (coluna faltando), CT-S09 (categoria inválida), CT-S11 (falta a 2ª planilha), CT-S12 (recupera após erro), CT-S13 (comparar com planilha inválida) |
| Borda | CT-S14 (1 e 2 linhas, aceitas), CT-S15 (0 linhas válidas, recusada), CT-S16 (diferença 0 pp → empate técnico) |

### 10.5 O que cada suíte cobre

| Pasta/arquivo | Nível | O que cobre |
|---|---|---|
| `backend/tests/test_unitarios.py` | Unitário | Funções do `app.py`: faixas de risco, preparo dos dados, leitura e validação das planilhas |
| `backend/tests/test_integracao.py` | Integração | Pipeline planilha → modelo real → análise; propriedades do modelo |
| `backend/tests/test_integracao_http.py` | Integração | Rotas da API, códigos HTTP, mensagens de erro e CORS |
| `e2e/` | Sistema | Fluxo completo no navegador (Selenium): caminho feliz, inválidos e borda |

Os defeitos encontrados estão registrados em [`DEFEITOS.md`](DEFEITOS.md).

---

## 11. Problemas comuns

**A API não sobe, ou o pytest para com `AttributeError: Can't get attribute '_RemainderColsList'`.**

O scikit-learn instalado está numa versão diferente da 1.6.1. Isso costuma acontecer quando algum `pip install` sem versão fixa (por exemplo, `pip install imbalanced-learn`) atualiza o scikit-learn junto. Para resolver:

```bash
py -3.13 -m pip install scikit-learn==1.6.1 imbalanced-learn==0.13.0
```

**O site abre, mas mostra "Não foi possível conectar à API".**

A API não está ligada, ou está em outra porta. Ligue com `--port 8000`.

**Erro de CORS no navegador.**

O site precisa estar em `http://localhost:5173`. Se o Vite abrir em outra porta, feche o outro processo que está usando a 5173.

**O teste de sistema falha logo no início.**

A API e o site precisam estar ligados **antes** de rodar o `pytest e2e`.

---

## 12. Tecnologias

- **IA e dados:** Python, pandas, NumPy, scikit-learn, imbalanced-learn, Jupyter
- **Backend:** FastAPI, Uvicorn, joblib, openpyxl
- **Frontend:** React, TypeScript, Vite, React Router
- **Testes:** pytest, pytest-cov, FastAPI TestClient (httpx), Selenium WebDriver
