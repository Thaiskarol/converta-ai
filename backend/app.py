"""
API do Converta AI
- POST /analisar  -> recebe 1 planilha e devolve o diagnóstico da campanha
- POST /comparar  -> recebe 2 planilhas (A e B) e diz em qual alocar esforço
- GET  /modelo-planilha -> baixa um CSV modelo com as colunas certas
"""
from pathlib import Path
import io
import json

import joblib
import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

# ---------------------------------------------------------------
# 1. Caminhos e carregamento do modelo
# ---------------------------------------------------------------
RAIZ = Path(__file__).resolve().parent.parent
PASTA_MODELO = RAIZ / "ia" / "dados_preparados"

modelo = joblib.load(PASTA_MODELO / "modelo_final.pkl")
info = json.loads((PASTA_MODELO / "modelo_info.json").read_text(encoding="utf-8"))
COLUNAS_MODELO = info["colunas_entrada"]

# Classe 1 = "não converteu" (alvo invertido no Bloco 9)
IDX_NAO_CONVERTE = list(modelo.classes_).index(1)
LIMIAR = 0.5  # probabilidade a partir da qual o cliente é marcado "em risco"

# ---------------------------------------------------------------
# 2. Colunas que a planilha precisa ter
# ---------------------------------------------------------------
COLUNAS_NUMERICAS = [
    "Age", "Income", "AdSpend", "ClickThroughRate", "WebsiteVisits",
    "PagesPerVisit", "TimeOnSite", "SocialShares", "EmailOpens",
    "EmailClicks", "PreviousPurchases", "LoyaltyPoints",
]
VALORES_VALIDOS = {
    "Gender": ["Female", "Male"],
    "CampaignChannel": ["Email", "PPC", "Referral", "SEO", "Social Media"],
    "CampaignType": ["Awareness", "Consideration", "Conversion", "Retention"],
}
COLUNAS_CATEGORICAS = list(VALORES_VALIDOS)
COLUNAS_OBRIGATORIAS = COLUNAS_NUMERICAS + COLUNAS_CATEGORICAS

# Conferência: toda coluna do modelo precisa ser gerada a partir da planilha
_possiveis = set(COLUNAS_NUMERICAS) | {
    f"{col}_{v}" for col, vals in VALORES_VALIDOS.items() for v in vals
}
_desconhecidas = [c for c in COLUNAS_MODELO if c not in _possiveis]
if _desconhecidas:
    print("ATENÇÃO: colunas do modelo que a API não sabe gerar:", _desconhecidas)

# ---------------------------------------------------------------
# 3. Comportamentos analisados (os que mais pesaram no Bloco 22)
# ---------------------------------------------------------------
COMPORTAMENTOS = {
    "EmailOpens": ("E-mails abertos",
                   "Revise assunto, horário e frequência dos e-mails."),
    "EmailClicks": ("Cliques nos e-mails",
                    "Deixe a chamada para ação do e-mail mais clara e direta."),
    "TimeOnSite": ("Tempo no site",
                   "Revise a página de destino: velocidade, clareza da oferta e facilidade de compra."),
    "PagesPerVisit": ("Páginas por visita",
                      "Facilite o caminho até o produto (menos cliques até a compra)."),
    "WebsiteVisits": ("Visitas ao site",
                      "Use remarketing para trazer o cliente de volta ao site."),
    "ClickThroughRate": ("Taxa de cliques no anúncio",
                         "Teste outro criativo ou outra chamada no anúncio."),
    "SocialShares": ("Compartilhamentos",
                     "Crie conteúdo que incentive o compartilhamento."),
    "AdSpend": ("Investimento por cliente",
                "Clientes em risco receberam menos investimento: avalie redistribuir a verba."),
}

# Referência: média de quem COMPROU na base original
_base = pd.read_csv(RAIZ / "ia" / "dados" / "digital_marketing_campaign_dataset.csv")
REFERENCIA = _base.loc[_base["Conversion"] == 1, list(COMPORTAMENTOS)].mean()

# ---------------------------------------------------------------
# 4. App e CORS (permite o site em localhost:5173 chamar a API)
# ---------------------------------------------------------------
app = FastAPI(title="Converta AI")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------
# 5. Funções auxiliares
# ---------------------------------------------------------------
async def ler_planilha(arquivo: UploadFile) -> pd.DataFrame:
    conteudo = await arquivo.read()
    nome = (arquivo.filename or "").lower()

    try:
        if nome.endswith(".csv"):
            # sep=None detecta sozinho se é vírgula ou ponto e vírgula (Excel BR)
            df = pd.read_csv(io.BytesIO(conteudo), sep=None, engine="python",
                             encoding="utf-8-sig")
        elif nome.endswith(".xlsx"):
            abas = pd.read_excel(io.BytesIO(conteudo), sheet_name=None)
            df = next((a for a in abas.values() if "Age" in a.columns), list(abas.values())[0])
        else:
            raise HTTPException(400, f"{arquivo.filename}: envie um arquivo .csv ou .xlsx.")
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(400, f"Não foi possível ler o arquivo {arquivo.filename}.")

    df.columns = [str(c).strip() for c in df.columns]

    faltando = [c for c in COLUNAS_OBRIGATORIAS if c not in df.columns]
    if faltando:
        raise HTTPException(400, f"{arquivo.filename}: colunas faltando: {', '.join(faltando)}")

    # Números: aceita vírgula decimal (padrão brasileiro)
    for col in COLUNAS_NUMERICAS:
        if not pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].astype(str).str.replace(",", ".", regex=False)
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Categorias: confere se os valores são os mesmos do treino
    for col, validos in VALORES_VALIDOS.items():
        df[col] = df[col].astype(str).str.strip()
        invalidos = sorted(set(df[col]) - set(validos))
        if invalidos:
            raise HTTPException(
                400,
                f"{arquivo.filename}: valores inválidos em {col}: {invalidos}. "
                f"Use apenas: {validos}",
            )

    df = df.dropna(subset=COLUNAS_OBRIGATORIAS).reset_index(drop=True)
    if df.empty:
        raise HTTPException(400, f"{arquivo.filename}: nenhuma linha válida.")
    return df


def preparar_x(df: pd.DataFrame) -> pd.DataFrame:
    """Mesma receita do treino: One-Hot + colunas na ordem do modelo.
    O scaler já está dentro do modelo_final.pkl (pipeline)."""
    X = pd.get_dummies(df[COLUNAS_OBRIGATORIAS], columns=COLUNAS_CATEGORICAS, dtype=int)
    X = X.reindex(columns=COLUNAS_MODELO, fill_value=0)
    return X.astype(float)


def nivel_de_risco(pct: float) -> str:
    # Faixas definidas pelo grupo. Referência: no teste, o modelo
    # marcou 288 de 1.200 clientes (24%).
    if pct < 20:
        return "baixo"
    if pct <= 35:
        return "moderado"
    return "alto"


def calcular_sinais(df: pd.DataFrame, em_risco: pd.Series) -> list:
    grupo = df[em_risco] if em_risco.any() else df
    sinais = []
    for col, (nome, dica) in COMPORTAMENTOS.items():
        ref = float(REFERENCIA[col])
        if ref == 0:
            continue
        media = float(grupo[col].mean())
        sinais.append({
            "variavel": col,
            "nome": nome,
            "media_clientes_em_risco": round(media, 2),
            "media_quem_compra": round(ref, 2),
            "diferenca_pct": round((media - ref) / ref * 100, 1),
            "dica": dica,
        })
    # Mais negativo primeiro = comportamento mais abaixo de quem compra
    sinais.sort(key=lambda s: s["diferenca_pct"])
    return sinais


def resumo_por_grupo(df: pd.DataFrame, em_risco: pd.Series, coluna: str) -> list:
    tabela = (
        pd.DataFrame({"grupo": df[coluna], "risco": em_risco})
        .groupby("grupo")["risco"]
        .agg(clientes="size", em_risco="sum")
        .reset_index()
    )
    return [
        {
            "grupo": str(l.grupo),
            "clientes": int(l.clientes),
            "em_risco": int(l.em_risco),
            "pct_risco": round(float(l.em_risco) / float(l.clientes) * 100, 1),
        }
        for l in tabela.itertuples()
    ]


def analisar_df(df: pd.DataFrame) -> dict:
    X = preparar_x(df)
    prob = modelo.predict_proba(X)[:, IDX_NAO_CONVERTE]
    em_risco = pd.Series(prob >= LIMIAR)

    total = len(df)
    qtd_risco = int(em_risco.sum())
    pct = round(qtd_risco / total * 100, 1)

    sinais = calcular_sinais(df, em_risco)
    principais = [s for s in sinais if s["diferenca_pct"] <= -5][:3]
    recomendacoes = [s["dica"] for s in principais] or [
        "Nenhum comportamento ficou muito abaixo do padrão de quem compra."
    ]

    return {
        "resumo": {
            "clientes_analisados": total,
            "em_risco": qtd_risco,
            "fora_de_risco": total - qtd_risco,
            "pct_risco": pct,
            "nivel": nivel_de_risco(pct),
            "risco_medio": round(float(prob.mean()) * 100, 1),
            "investimento_em_risco": round(float(df.loc[em_risco, "AdSpend"].sum()), 2),
        },
        "sinais": sinais,
        "principais_sinais": principais,
        "recomendacoes": recomendacoes,
        "por_canal": resumo_por_grupo(df, em_risco, "CampaignChannel"),
        "por_tipo": resumo_por_grupo(df, em_risco, "CampaignType"),
    }

# ---------------------------------------------------------------
# 6. Endpoints
# ---------------------------------------------------------------
@app.get("/")
def status():
    return {
        "status": "ok",
        "modelo": "SVM",
        "colunas_esperadas": COLUNAS_OBRIGATORIAS,
        "f1_validacao_cruzada": info.get("f1_validacao_cruzada"),
    }


@app.post("/analisar")
async def analisar(arquivo: UploadFile = File(...)):
    df = await ler_planilha(arquivo)
    return {"arquivo": arquivo.filename, **analisar_df(df)}


@app.post("/comparar")
async def comparar(campanha_a: UploadFile = File(...),
                   campanha_b: UploadFile = File(...)):
    a = analisar_df(await ler_planilha(campanha_a))
    b = analisar_df(await ler_planilha(campanha_b))

    pa, pb = a["resumo"]["pct_risco"], b["resumo"]["pct_risco"]
    diferenca = round(abs(pa - pb), 1)

    if diferenca < 2:  # margem definida pelo grupo
        melhor = None
        mensagem = (f"Empate técnico: as campanhas têm risco parecido "
                    f"({pa}% x {pb}%). Compare os sinais de cada uma.")
    else:
        melhor = "A" if pa < pb else "B"
        pior = "B" if melhor == "A" else "A"
        mensagem = (f"Aloque mais esforço na Campanha {melhor}: ela tem "
                    f"{diferenca} pontos percentuais a menos de clientes em risco. "
                    f"Antes de investir mais na Campanha {pior}, corrija os sinais apontados.")

    return {
        "campanha_a": {"arquivo": campanha_a.filename, **a},
        "campanha_b": {"arquivo": campanha_b.filename, **b},
        "melhor": melhor,
        "diferenca_pp": diferenca,
        "mensagem": mensagem,
    }


@app.get("/modelo-planilha")
def modelo_planilha():
    exemplo = pd.DataFrame([{
        "Age": 35, "Gender": "Female", "Income": 60000,
        "CampaignChannel": "Social Media", "CampaignType": "Conversion",
        "AdSpend": 5000, "ClickThroughRate": 0.15, "WebsiteVisits": 25,
        "PagesPerVisit": 5.5, "TimeOnSite": 7.5, "SocialShares": 50,
        "EmailOpens": 10, "EmailClicks": 5,
        "PreviousPurchases": 5, "LoyaltyPoints": 2500,
    }])
    return Response(
        content=exemplo.to_csv(index=False),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=modelo_converta_ai.csv"},
    )
