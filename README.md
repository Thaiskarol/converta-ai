# Converta AI

Previsor de conversão em marketing digital. O usuário envia uma planilha (CSV ou XLSX) de uma campanha e o sistema estima quais clientes têm risco de **não converter**, mostra os principais sinais e permite comparar duas campanhas.

- **Backend:** FastAPI + modelo SVM (`ia/dados_preparados/modelo_final.pkl`)
- **Frontend:** React + TypeScript + Vite
- **IA:** notebook, dados e modelo na pasta `ia`

## Requisitos

- **Python 3.13** (o `scikit-learn==1.6.1` do projeto não instala em versões mais novas; veja DEF-02 em `DEFEITOS.md`)
- Node.js e npm (frontend)
- Google Chrome (testes de sistema)

## Como executar o sistema

```bash
# Backend (na pasta backend)
py -3.13 -m pip install -r requirements.txt
py -3.13 -m uvicorn app:app --port 8000

# Frontend (em outro terminal, na pasta frontend)
npm install
npm run dev        # abre em http://localhost:5173
```

A porta 5173 é a única liberada no CORS do backend.

## Como executar os testes

Todos os comandos usam Python 3.13. No Linux/Mac, troque `py -3.13` por `python3.13`.

### 1. Instalar as dependências de teste (uma vez)

```bash
cd backend
py -3.13 -m pip install -r requirements.txt pytest httpx pytest-cov
py -3.13 -m pip install -r ../e2e/requirements-e2e.txt
```

### 2. Testes unitários e de integração (na pasta `backend`)

```bash
py -3.13 -m pytest tests/test_unitarios.py -v
py -3.13 -m pytest tests/test_integracao.py tests/test_integracao_http.py -v
```

### 3. Cobertura do `app.py`

```bash
py -3.13 -m pytest tests --cov=app --cov-report=term-missing --cov-report=html
```

O relatório fica em `backend/htmlcov/index.html`.

### 4. Testes de sistema (Selenium, na raiz do projeto)

Antes, deixe a API e o site ligados, cada um em um terminal (veja "Como executar o sistema"). Depois:

```bash
py -3.13 -m pytest e2e -v --junitxml=resultado_e2e.xml
```

O Chrome abre sozinho e as capturas de tela são salvas em `e2e/evidencias/`. A execução leva cerca de 1 min 30 s.

### Estrutura dos testes

| Pasta/arquivo | Nível | O que cobre |
|---|---|---|
| `backend/tests/test_unitarios.py` | Unitário | Funções do `app.py` (limites de risco, preparo dos dados, planilhas) |
| `backend/tests/test_integracao.py` | Integração | Pipeline planilha → modelo real → análise |
| `backend/tests/test_integracao_http.py` | Integração | Endpoints, códigos HTTP e CORS |
| `e2e/` | Sistema | Fluxo completo no navegador (Selenium) |

Defeitos encontrados: veja `DEFEITOS.md`.

---

## Notas do template Vite (frontend)

O frontend foi criado a partir do template React + TypeScript + Vite. O conteúdo original do README do template foi mantido abaixo.

# React + TypeScript + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the ESLint configuration

If you are developing a production application, we recommend updating the configuration to enable type-aware lint rules:

```js
export default defineConfig([
  globalIgnores(['dist']),
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      // Other configs...

      // Remove tseslint.configs.recommended and replace with this
      tseslint.configs.recommendedTypeChecked,
      // Alternatively, use this for stricter rules
      tseslint.configs.strictTypeChecked,
      // Optionally, add this for stylistic rules
      tseslint.configs.stylisticTypeChecked,

      // Other configs...
    ],
    languageOptions: {
      parserOptions: {
        project: ['./tsconfig.node.json', './tsconfig.app.json'],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
])

```

You can also install [eslint-plugin-react-x](https://npmx.dev/package/eslint-plugin-react-x) and [eslint-plugin-react-dom](https://npmx.dev/package/eslint-plugin-react-dom) for React-specific lint rules:

```js
// eslint.config.js
import reactX from 'eslint-plugin-react-x'
import reactDom from 'eslint-plugin-react-dom'

export default defineConfig([
  globalIgnores(['dist']),
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      // Other configs...
      // Enable lint rules for React
      reactX.configs['recommended-typescript'],
      // Enable lint rules for React DOM
      reactDom.configs.recommended,
    ],
    languageOptions: {
      parserOptions: {
        project: ['./tsconfig.node.json', './tsconfig.app.json'],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
])

```