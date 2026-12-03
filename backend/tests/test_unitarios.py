"""
Testes UNITÁRIOS do backend (app.py) - Converta AI.

Cada teste verifica UMA função isolada. Padrão usado: Arrange-Act-Assert
  (preparar os dados -> chamar a função -> conferir o resultado).

Os códigos CT-Uxx ligam cada teste ao caso de teste do Plano de Teste.
"""
import io

import pandas as pd
import pytest
from fastapi import HTTPException

import app as api


# ===============================================================
# nivel_de_risco  (faixas: <20 baixo | 20-35 moderado | >35 alto)
# ===============================================================
@pytest.mark.parametrize("pct, esperado", [
    (0, "baixo"),
    (19.9, "baixo"),       # limite de baixo
    (20, "moderado"),      # fronteira
    (35, "moderado"),      # fronteira
    (35.1, "alto"),
    (100, "alto"),
])
def test_ct_u01_nivel_de_risco(pct, esperado):
    """CT-U01: classifica o percentual de risco na faixa correta."""
    assert api.nivel_de_risco(pct) == esperado


# ===============================================================
# preparar_x  (One-Hot + ordem das colunas do modelo)
# ===============================================================
def test_ct_u02_preparar_x_colunas_na_ordem_do_modelo(criar_df):
    """CT-U02: as colunas saem exatamente na ordem que o modelo espera."""
    X = api.preparar_x(criar_df(3))
    assert list(X.columns) == api.COLUNAS_MODELO
    assert len(X) == 3


def test_ct_u03_preparar_x_tudo_numerico(criar_df):
    """CT-U03: todas as colunas viram número (float)."""
    X = api.preparar_x(criar_df(2))
    assert all(str(tipo) == "float64" for tipo in X.dtypes)


def test_ct_u04_preparar_x_one_hot_correto(criar_df):
    """CT-U04: Social Media/Conversion/Female -> só essas colunas valem 1."""
    X = api.preparar_x(criar_df(1))
    esperado_1 = {"Gender_Female", "CampaignChannel_Social Media",
                  "CampaignType_Conversion"}
    for coluna in api.COLUNAS_MODELO:
        if coluna.startswith(("Gender_", "CampaignChannel_", "CampaignType_")):
            esperado = 1.0 if coluna in esperado_1 else 0.0
            assert X.loc[0, coluna] == esperado, coluna


# ===============================================================
# calcular_sinais  (compara clientes em risco x quem compra)
# ===============================================================
def test_ct_u05_sinais_ordenados_do_mais_abaixo_para_o_mais_acima(
        criar_df, referencia_controlada):
    """CT-U05: o comportamento mais abaixo de quem compra vem primeiro."""
    df = criar_df(2, EmailOpens=5, TimeOnSite=15)   # -50% e +100%
    sinais = api.calcular_sinais(df, pd.Series([True, True]))

    assert sinais[0]["variavel"] == "EmailOpens"
    assert sinais[0]["diferenca_pct"] == -50.0
    assert sinais[-1]["variavel"] == "TimeOnSite"
    assert sinais[-1]["diferenca_pct"] == 100.0
    diferencas = [s["diferenca_pct"] for s in sinais]
    assert diferencas == sorted(diferencas)


def test_ct_u06_sinais_ignora_referencia_zero(criar_df, referencia_controlada):
    """CT-U06: se a referência é 0, a variável é ignorada (evita divisão por 0)."""
    referencia_controlada["SocialShares"] = 0.0
    sinais = api.calcular_sinais(criar_df(1), pd.Series([True]))
    assert "SocialShares" not in [s["variavel"] for s in sinais]


def test_ct_u07_sinais_usa_so_clientes_em_risco(criar_df, referencia_controlada):
    """CT-U07: a média é calculada apenas com os clientes em risco."""
    df = criar_df(2, EmailOpens=[4, 8])
    sinais = api.calcular_sinais(df, pd.Series([True, False]))
    email = next(s for s in sinais if s["variavel"] == "EmailOpens")
    assert email["media_clientes_em_risco"] == 4.0


def test_ct_u08_sinais_sem_ninguem_em_risco_usa_todos(
        criar_df, referencia_controlada):
    """CT-U08: se ninguém está em risco, usa a base inteira (não quebra)."""
    df = criar_df(2, EmailOpens=[4, 8])
    sinais = api.calcular_sinais(df, pd.Series([False, False]))
    email = next(s for s in sinais if s["variavel"] == "EmailOpens")
    assert email["media_clientes_em_risco"] == 6.0


# ===============================================================
# resumo_por_grupo
# ===============================================================
def test_ct_u09_resumo_por_grupo(criar_df):
    """CT-U09: conta clientes, em risco e percentual por canal."""
    df = criar_df(3, CampaignChannel=["Email", "Email", "SEO"])
    em_risco = pd.Series([True, False, True])

    resumo = {g["grupo"]: g for g in api.resumo_por_grupo(df, em_risco, "CampaignChannel")}

    assert resumo["Email"] == {"grupo": "Email", "clientes": 2,
                               "em_risco": 1, "pct_risco": 50.0}
    assert resumo["SEO"] == {"grupo": "SEO", "clientes": 1,
                             "em_risco": 1, "pct_risco": 100.0}


# ===============================================================
# ler_planilha  (validação do arquivo enviado)
# ===============================================================
def test_ct_u10_ler_planilha_csv_valido(criar_df, criar_upload, rodar):
    """CT-U10: CSV válido é lido e devolve todas as linhas."""
    df = rodar(api.ler_planilha(criar_upload(criar_df(3))))
    assert len(df) == 3
    assert set(api.COLUNAS_OBRIGATORIAS).issubset(df.columns)


def test_ct_u11_ler_planilha_xlsx_valido(criar_df, criar_upload, rodar):
    """CT-U11: arquivo Excel (.xlsx) válido também é aceito."""
    df = rodar(api.ler_planilha(criar_upload(criar_df(2), nome="campanha.xlsx")))
    assert len(df) == 2


def test_ct_u12_ler_planilha_padrao_brasileiro(criar_df, criar_upload, rodar):
    """CT-U12: CSV do Excel BR (separador ';' e vírgula decimal) é aceito."""
    upload = criar_upload(criar_df(2), sep=";", decimal=",")
    df = rodar(api.ler_planilha(upload))
    assert len(df) == 2
    assert df["ClickThroughRate"].iloc[0] == pytest.approx(0.15)
    assert df["PagesPerVisit"].iloc[0] == pytest.approx(5.5)


def test_ct_u13_ler_planilha_extensao_invalida(criar_upload_bytes, rodar):
    """CT-U13: arquivo que não é .csv/.xlsx é recusado com erro 400."""
    with pytest.raises(HTTPException) as erro:
        rodar(api.ler_planilha(criar_upload_bytes(b"qualquer coisa", "dados.txt")))
    assert erro.value.status_code == 400
    assert ".csv ou .xlsx" in erro.value.detail


def test_ct_u14_ler_planilha_arquivo_vazio(criar_upload_bytes, rodar):
    """CT-U14: CSV vazio/ilegível devolve erro 400 amigável."""
    with pytest.raises(HTTPException) as erro:
        rodar(api.ler_planilha(criar_upload_bytes(b"", "vazio.csv")))
    assert erro.value.status_code == 400
    assert "Não foi possível ler" in erro.value.detail


def test_ct_u15_ler_planilha_coluna_faltando(criar_df, criar_upload, rodar):
    """CT-U15: falta uma coluna obrigatória -> erro 400 citando a coluna."""
    df = criar_df(2).drop(columns=["Income"])
    with pytest.raises(HTTPException) as erro:
        rodar(api.ler_planilha(criar_upload(df)))
    assert erro.value.status_code == 400
    assert "colunas faltando" in erro.value.detail
    assert "Income" in erro.value.detail


def test_ct_u16_ler_planilha_categoria_invalida(criar_df, criar_upload, rodar):
    """CT-U16: valor fora da lista (ex.: Gender='Outro') -> erro 400."""
    df = criar_df(2, Gender="Outro")
    with pytest.raises(HTTPException) as erro:
        rodar(api.ler_planilha(criar_upload(df)))
    assert erro.value.status_code == 400
    assert "valores inválidos em Gender" in erro.value.detail


def test_ct_u17_ler_planilha_descarta_linhas_com_numero_invalido(
        criar_df, criar_upload, rodar):
    """CT-U17: linha com texto no lugar de número é descartada."""
    df = criar_df(3, Age=[30, "abc", 40])
    resultado = rodar(api.ler_planilha(criar_upload(df)))
    assert len(resultado) == 2


def test_ct_u18_ler_planilha_nenhuma_linha_valida(criar_df, criar_upload, rodar):
    """CT-U18: se todas as linhas são inválidas -> erro 400."""
    df = criar_df(2, Age="abc")
    with pytest.raises(HTTPException) as erro:
        rodar(api.ler_planilha(criar_upload(df)))
    assert erro.value.status_code == 400
    assert "nenhuma linha válida" in erro.value.detail


def test_ct_u19_ler_planilha_ignora_espacos_nos_nomes_das_colunas(
        criar_df, criar_upload, rodar):
    """CT-U19: ' Age ' (com espaços) é tratado como 'Age'."""
    df = criar_df(1).rename(columns={"Age": " Age "})
    resultado = rodar(api.ler_planilha(criar_upload(df)))
    assert "Age" in resultado.columns


def test_ct_u24_ler_planilha_xlsx_com_varias_abas(criar_df, criar_upload_bytes, rodar):
    """CT-U24: Excel com 2 abas (instrucoes + dados): usa a aba que tem a coluna Age."""
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as escritor:
        pd.DataFrame({"Coluna": ["Age"], "Significado": ["Idade"]}).to_excel(
            escritor, sheet_name="Instrucoes", index=False)
        criar_df(3).to_excel(escritor, sheet_name="Dados", index=False)

    df = rodar(api.ler_planilha(criar_upload_bytes(buffer.getvalue(), "modelo.xlsx")))
    assert len(df) == 3
    assert "Age" in df.columns


def test_ct_u25_ler_planilha_xlsx_so_com_cabecalho(criar_df, criar_upload_bytes, rodar):
    """CT-U25: planilha modelo sem nenhum cliente preenchido -> erro 400."""
    buffer = io.BytesIO()
    criar_df(1).iloc[0:0].to_excel(buffer, index=False)   # só o cabeçalho
    with pytest.raises(HTTPException) as erro:
        rodar(api.ler_planilha(criar_upload_bytes(buffer.getvalue(), "vazia.xlsx")))
    assert erro.value.status_code == 400


# ===============================================================
# analisar_df  (com modelo FALSO, para o resultado ser previsível)
# ===============================================================
def test_ct_u20_analisar_df_contagens_e_nivel(
        criar_df, modelo_falso, referencia_controlada):
    """CT-U20: 3 de 10 clientes em risco -> 30% -> nível moderado."""
    df = criar_df(10, AdSpend=[500] * 3 + [5000] * 7)
    r = api.analisar_df(df)["resumo"]

    assert r["clientes_analisados"] == 10
    assert r["em_risco"] == 3
    assert r["fora_de_risco"] == 7
    assert r["pct_risco"] == 30.0
    assert r["nivel"] == "moderado"
    assert r["investimento_em_risco"] == 1500.0


def test_ct_u21_analisar_df_limiar_inclui_exatamente_50(
        criar_df, modelo_falso, referencia_controlada):
    """CT-U21: probabilidade exatamente 0.5 conta como 'em risco' (>=)."""
    r = api.analisar_df(criar_df(2, AdSpend=1000))["resumo"]
    assert r["em_risco"] == 2


def test_ct_u22_analisar_df_recomendacao_principal(
        criar_df, modelo_falso, referencia_controlada):
    """CT-U22: sinal muito abaixo do padrão gera a dica correspondente."""
    df = criar_df(10, AdSpend=[500] * 3 + [5000] * 7)   # AdSpend -90% nos em risco
    resultado = api.analisar_df(df)

    assert resultado["principais_sinais"][0]["variavel"] == "AdSpend"
    assert resultado["recomendacoes"] == [api.COMPORTAMENTOS["AdSpend"][1]]


def test_ct_u23_analisar_df_sem_sinais_fortes(
        criar_df, modelo_falso, referencia_controlada):
    """CT-U23: sem diferença relevante, devolve a mensagem padrão."""
    resultado = api.analisar_df(criar_df(5, AdSpend=5000))
    assert resultado["principais_sinais"] == []
    assert "Nenhum comportamento" in resultado["recomendacoes"][0]
