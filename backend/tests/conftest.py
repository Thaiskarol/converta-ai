"""
conftest.py - configurações compartilhadas por todos os testes.

O pytest carrega este arquivo automaticamente. Aqui ficam as "fixtures":
pequenas peças reutilizáveis (dados de exemplo, upload falso, modelo falso).
"""
import asyncio
import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from fastapi import UploadFile

# Permite fazer "import app" (o app.py fica na pasta acima de tests/)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Linha de exemplo VÁLIDA (a mesma da planilha-modelo da API)
LINHA_VALIDA = {
    "Age": 35, "Gender": "Female", "Income": 60000,
    "CampaignChannel": "Social Media", "CampaignType": "Conversion",
    "AdSpend": 5000, "ClickThroughRate": 0.15, "WebsiteVisits": 25,
    "PagesPerVisit": 5.5, "TimeOnSite": 7.5, "SocialShares": 50,
    "EmailOpens": 10, "EmailClicks": 5,
    "PreviousPurchases": 5, "LoyaltyPoints": 2500,
}


@pytest.fixture
def linha_valida():
    """Uma cópia da linha válida (pode ser alterada à vontade no teste)."""
    return dict(LINHA_VALIDA)


@pytest.fixture
def criar_df():
    """Cria um DataFrame com n linhas válidas.
    Exemplo: criar_df(3, AdSpend=[100, 200, 300], Gender="Male")"""
    def _criar(n=1, **alteracoes):
        df = pd.DataFrame([dict(LINHA_VALIDA) for _ in range(n)])
        for coluna, valor in alteracoes.items():
            df[coluna] = valor
        return df
    return _criar


@pytest.fixture
def criar_upload():
    """Transforma um DataFrame em um arquivo enviado (UploadFile),
    como se o usuário tivesse feito upload pelo site."""
    def _criar(df, nome="campanha.csv", sep=",", decimal="."):
        buffer = io.BytesIO()
        if nome.endswith(".xlsx"):
            df.to_excel(buffer, index=False)
        else:
            texto = df.to_csv(index=False, sep=sep, decimal=decimal)
            buffer.write(texto.encode("utf-8"))
        buffer.seek(0)
        return UploadFile(file=buffer, filename=nome)
    return _criar


@pytest.fixture
def criar_upload_bytes():
    """Cria um upload a partir de bytes crus (para testar arquivos estranhos)."""
    def _criar(conteudo: bytes, nome="campanha.csv"):
        return UploadFile(file=io.BytesIO(conteudo), filename=nome)
    return _criar


@pytest.fixture
def rodar():
    """Executa funções assíncronas (async def) dentro de um teste normal."""
    return asyncio.run


class ModeloFalso:
    """Modelo simulado e previsível (um 'dublê' do modelo SVM real).

    Probabilidade de NÃO converter:
      - AdSpend < 1000   -> 0.9 (em risco)
      - AdSpend == 1000  -> 0.5 (exatamente no limiar)
      - AdSpend > 1000   -> 0.1 (fora de risco)
    """
    classes_ = [0, 1]

    def predict_proba(self, X):
        gasto = X["AdSpend"].to_numpy()
        p = np.where(gasto < 1000, 0.9, np.where(gasto == 1000, 0.5, 0.1))
        return np.column_stack([1 - p, p])


@pytest.fixture
def modelo_falso(monkeypatch):
    """Troca o modelo real pelo ModeloFalso durante o teste."""
    import app as api
    monkeypatch.setattr(api, "modelo", ModeloFalso())
    monkeypatch.setattr(api, "IDX_NAO_CONVERTE", 1)


@pytest.fixture
def referencia_controlada(monkeypatch, linha_valida):
    """Troca a referência (média de quem comprou) por valores conhecidos:
    iguais aos da linha válida. Assim, uma linha válida gera diferença 0%."""
    import app as api
    ref = pd.Series({c: float(linha_valida[c]) for c in api.COMPORTAMENTOS})
    monkeypatch.setattr(api, "REFERENCIA", ref)
    return ref
