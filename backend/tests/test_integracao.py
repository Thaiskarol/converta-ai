"""
Testes de INTEGRAÇÃO do backend (app.py) - Converta AI.

Aqui as peças trabalham JUNTAS:
  upload -> ler_planilha -> preparar_x -> modelo -> analisar_df -> resposta

Alguns testes usam o MODELO REAL (modelo_final.pkl); outros usam o
modelo falso, quando precisamos de um resultado previsível.
"""
import pytest
from fastapi import HTTPException

import app as api


# ===============================================================
# Fluxo completo com o MODELO REAL
# ===============================================================
def test_ct_i01_pipeline_completo_com_modelo_real(
        criar_df, criar_upload, rodar):
    """CT-I01: planilha -> leitura -> preparo -> modelo real -> diagnóstico."""
    df = rodar(api.ler_planilha(criar_upload(criar_df(5))))
    resultado = api.analisar_df(df)

    resumo = resultado["resumo"]
    assert resumo["clientes_analisados"] == 5
    assert resumo["em_risco"] + resumo["fora_de_risco"] == 5
    assert 0 <= resumo["pct_risco"] <= 100
    assert resumo["nivel"] in {"baixo", "moderado", "alto"}


def test_ct_i02_resposta_tem_todas_as_chaves(criar_df, criar_upload, rodar):
    """CT-I02: o diagnóstico traz todas as seções que o site espera."""
    df = rodar(api.ler_planilha(criar_upload(criar_df(5))))
    resultado = api.analisar_df(df)
    for chave in ["resumo", "sinais", "principais_sinais",
                  "recomendacoes", "por_canal", "por_tipo"]:
        assert chave in resultado


def test_ct_i03_totais_por_canal_batem_com_o_total(criar_df, criar_upload, rodar):
    """CT-I03: a soma dos clientes por canal/tipo = total analisado."""
    df = criar_df(4, CampaignChannel=["Email", "SEO", "PPC", "Email"],
                  CampaignType=["Awareness", "Retention", "Conversion", "Awareness"])
    resultado = api.analisar_df(rodar(api.ler_planilha(criar_upload(df))))

    assert sum(g["clientes"] for g in resultado["por_canal"]) == 4
    assert sum(g["clientes"] for g in resultado["por_tipo"]) == 4


# ===============================================================
# Endpoints (chamados diretamente, sem subir o servidor)
# ===============================================================
def test_ct_i04_endpoint_status():
    """CT-I04: GET / informa que a API está ok e as colunas esperadas."""
    resposta = api.status()
    assert resposta["status"] == "ok"
    assert resposta["colunas_esperadas"] == api.COLUNAS_OBRIGATORIAS


def test_ct_i05_endpoint_analisar(criar_df, criar_upload, rodar):
    """CT-I05: POST /analisar devolve o nome do arquivo e o diagnóstico."""
    resposta = rodar(api.analisar(criar_upload(criar_df(3), nome="minha.csv")))
    assert resposta["arquivo"] == "minha.csv"
    assert resposta["resumo"]["clientes_analisados"] == 3


def test_ct_i06_endpoint_analisar_propaga_erro(criar_upload_bytes, rodar):
    """CT-I06: arquivo inválido em /analisar vira erro 400 para o usuário."""
    with pytest.raises(HTTPException) as erro:
        rodar(api.analisar(criar_upload_bytes(b"abc", "dados.pdf")))
    assert erro.value.status_code == 400


def test_ct_i07_planilha_modelo_e_aceita_pela_propria_api(
        criar_upload_bytes, rodar):
    """CT-I07: o CSV baixado em /modelo-planilha passa na validação do /analisar."""
    modelo = api.modelo_planilha()
    assert modelo.media_type == "text/csv"
    assert "modelo_converta_ai.csv" in modelo.headers["content-disposition"]

    upload = criar_upload_bytes(modelo.body, "modelo_converta_ai.csv")
    resposta = rodar(api.analisar(upload))
    assert resposta["resumo"]["clientes_analisados"] == 1


# ===============================================================
# /comparar  (modelo falso: A tem baixo risco, B tem alto risco)
# ===============================================================
@pytest.fixture
def campanhas(criar_df, criar_upload):
    """A: gasto alto (0% em risco)  |  B: gasto baixo (100% em risco)."""
    def _criar(df_a, df_b):
        return criar_upload(df_a, "a.csv"), criar_upload(df_b, "b.csv")
    return _criar


def test_ct_i08_comparar_escolhe_campanha_com_menos_risco(
        criar_df, campanhas, modelo_falso, referencia_controlada, rodar):
    """CT-I08: recomenda a campanha com menos clientes em risco."""
    a, b = campanhas(criar_df(5, AdSpend=5000), criar_df(5, AdSpend=500))
    r = rodar(api.comparar(a, b))

    assert r["melhor"] == "A"
    assert r["diferenca_pp"] == 100.0
    assert "Campanha A" in r["mensagem"]


def test_ct_i09_comparar_inverte_quando_b_e_melhor(
        criar_df, campanhas, modelo_falso, referencia_controlada, rodar):
    """CT-I09: se B tem menos risco, a recomendação passa a ser B."""
    a, b = campanhas(criar_df(5, AdSpend=500), criar_df(5, AdSpend=5000))
    r = rodar(api.comparar(a, b))
    assert r["melhor"] == "B"


def test_ct_i10_comparar_empate_tecnico(
        criar_df, campanhas, modelo_falso, referencia_controlada, rodar):
    """CT-I10: diferença < 2 pontos percentuais = empate técnico."""
    a, b = campanhas(criar_df(5, AdSpend=5000), criar_df(5, AdSpend=5000))
    r = rodar(api.comparar(a, b))

    assert r["melhor"] is None
    assert r["diferenca_pp"] == 0.0
    assert "Empate técnico" in r["mensagem"]


def test_ct_i11_comparar_traz_diagnostico_das_duas(
        criar_df, campanhas, modelo_falso, referencia_controlada, rodar):
    """CT-I11: a resposta inclui o diagnóstico completo de A e de B."""
    a, b = campanhas(criar_df(2, AdSpend=5000), criar_df(3, AdSpend=500))
    r = rodar(api.comparar(a, b))

    assert r["campanha_a"]["arquivo"] == "a.csv"
    assert r["campanha_a"]["resumo"]["clientes_analisados"] == 2
    assert r["campanha_b"]["arquivo"] == "b.csv"
    assert r["campanha_b"]["resumo"]["clientes_analisados"] == 3


def test_ct_i12_comparar_erro_em_uma_planilha(
        criar_df, criar_upload, criar_upload_bytes, rodar):
    """CT-I12: se uma das planilhas é inválida, a comparação falha com 400."""
    boa = criar_upload(criar_df(2), "a.csv")
    ruim = criar_upload_bytes(b"abc", "b.txt")
    with pytest.raises(HTTPException) as erro:
        rodar(api.comparar(boa, ruim))
    assert erro.value.status_code == 400
