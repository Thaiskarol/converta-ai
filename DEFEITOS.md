# Registro de defeitos — Converta AI

Defeitos encontrados durante os testes (unitários, integração e sistema).

| ID | Título | Gravidade | Situação |
|---|---|---|---|
| DEF-01 | Célula vazia em coluna de categoria recusa a planilha inteira | Média | Aberto |
| DEF-02 | Versão do Python/scikit-learn não documentada impede abrir o modelo | Alta | Mitigado (documentado no README) |

---

## DEF-01 — Célula vazia em coluna de categoria recusa a planilha inteira

**Onde:** `backend/app.py`, função `ler_planilha` (validação de categorias).

**Descrição:** se uma única célula de `Gender`, `CampaignChannel` ou `CampaignType` estiver vazia, a API responde 400 e rejeita **o arquivo todo**. Para colunas numéricas o comportamento é outro: a linha com problema é descartada e as demais são analisadas. O tratamento é inconsistente entre os dois tipos de coluna.

**Causa provável:** a coluna é convertida com `astype(str)` antes da validação. Uma célula vazia vira o texto `"nan"`, que não está na lista de valores válidos. Por isso o `dropna` que vem depois nunca chega a descartar essas linhas.

**Passos para reproduzir:**
1. Abra `ia/exemplos/campanha_A.csv` e apague o valor de `Gender` em uma linha qualquer (deixe a célula vazia).
2. Suba a API e o site (`uvicorn app:app --port 8000` e `npm run dev`).
3. Em "Corrigir campanha", envie o arquivo alterado e clique em "Analisar campanha".

**Resultado obtido:** erro 400 com a mensagem `valores inválidos em Gender: ['nan']. Use apenas: ...` e nenhuma análise. As outras 249 linhas, que estavam corretas, também são perdidas.

**Resultado esperado:** descartar só a linha com a célula vazia (como acontece nas colunas numéricas) ou, no mínimo, indicar que há uma célula vazia e em qual linha, sem citar `nan`.

**Como testar a correção (teste de regressão):** enviar um CSV com uma célula vazia em `Gender` e conferir que a resposta é 200 com `clientes_analisados` igual ao total menos 1.

**Situação:** aberto. Não corrigido nesta etapa.

---

## DEF-02 — Versão do Python/scikit-learn não documentada impede abrir o modelo

**Onde:** ambiente de execução (`backend/requirements.txt`, README).

**Descrição:** o `modelo_final.pkl` foi treinado com `scikit-learn==1.6.1` e `imbalanced-learn==0.13.0`. Com outra versão do scikit-learn, o arquivo não carrega e a API não sobe. O scikit-learn 1.6.1 só instala em Python 3.9 a 3.13, então com um Python mais novo a instalação fixada também falha. O README não informava a versão do Python a usar.

**Passos para reproduzir:**
1. Crie um ambiente virtual com um Python diferente do usado no projeto (por exemplo, mais novo).
2. Instale dependências sem respeitar o `requirements.txt` (scikit-learn mais recente).
3. Rode `uvicorn app:app --port 8000` ou `pytest tests`.

**Resultado obtido:** erro ao carregar o modelo ou ao instalar as dependências; a API não inicia e os testes de integração não executam.

**Resultado esperado:** instalação limpa seguindo o README, sem erro.

**Correção/mitigação:** README atualizado com a versão do Python (3.13) e o comando de instalação. Não há trava automática de versão no código.

**Situação:** mitigado (documentado). Melhoria sugerida: falhar com mensagem clara se a versão do scikit-learn for diferente da esperada.