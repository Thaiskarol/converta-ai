"""
Testes de INTEGRACAO front <-> API (via HTTP) - Converta AI

Usa o TestClient do FastAPI: envia requisicoes HTTP de verdade (multipart,
JSON, cabecalhos CORS) para a API, do mesmo jeito que o site (api.ts) faz.
Confere o "contrato": nomes dos campos e formato da resposta que o site espera.
"""
import pytest
from fastapi.testclient import TestClient

import app as api

ORIGEM_SITE = "http://localhost:5173"


@pytest.fixture
def cliente():
    return TestClient(api.app)


@pytest.fixture
def csv_valido(criar_df):
    return criar_df(5).to_csv(index=False).encode("utf-8")


def _arquivo(conteudo, nome="campanha.csv"):
    return (nome, conteudo, "text/csv")


def test_ct_i13_get_status_via_http(cliente):
    """CT-I13: GET / responde 200 com status ok."""
    resposta = cliente.get("/")
    assert resposta.status_code == 200
    assert resposta.json()["status"] == "ok"


def test_ct_i14_analisar_via_http_contrato_do_site(cliente, csv_valido):
    """CT-I14: POST /analisar (campo 'arquivo') devolve o formato que o site espera."""
    resposta = cliente.post("/analisar", files={"arquivo": _arquivo(csv_valido, "minha.csv")})
    assert resposta.status_code == 200
    dados = resposta.json()

    assert dados["arquivo"] == "minha.csv"
    assert set(dados["resumo"]) == {
        "clientes_analisados", "em_risco", "fora_de_risco", "pct_risco",
        "nivel", "risco_medio", "investimento_em_risco"}
    for chave in ["sinais", "principais_sinais", "recomendacoes", "por_canal", "por_tipo"]:
        assert isinstance(dados[chave], list)
    assert dados["resumo"]["nivel"] in {"baixo", "moderado", "alto"}
    assert set(dados["sinais"][0]) == {
        "variavel", "nome", "media_clientes_em_risco",
        "media_quem_compra", "diferenca_pct", "dica"}


def test_ct_i15_analisar_com_nome_de_campo_errado(cliente, csv_valido):
    """CT-I15: se o campo nao se chamar 'arquivo', a API recusa (422)."""
    resposta = cliente.post("/analisar", files={"planilha": _arquivo(csv_valido)})
    assert resposta.status_code == 422


def test_ct_i16_analisar_arquivo_invalido_devolve_erro_legivel(cliente):
    """CT-I16: erro 400 com 'detail' em texto (o site mostra esse texto na tela)."""
    resposta = cliente.post("/analisar", files={"arquivo": _arquivo(b"abc", "dados.txt")})
    assert resposta.status_code == 400
    assert isinstance(resposta.json()["detail"], str)
    assert ".csv ou .xlsx" in resposta.json()["detail"]


def test_ct_i17_comparar_via_http_contrato_do_site(cliente, csv_valido):
    """CT-I17: POST /comparar (campos campanha_a e campanha_b) devolve o formato esperado."""
    resposta = cliente.post("/comparar", files={
        "campanha_a": _arquivo(csv_valido, "a.csv"),
        "campanha_b": _arquivo(csv_valido, "b.csv"),
    })
    assert resposta.status_code == 200
    dados = resposta.json()

    assert set(dados) == {"campanha_a", "campanha_b", "melhor", "diferenca_pp", "mensagem"}
    assert dados["melhor"] in {"A", "B", None}
    assert dados["campanha_a"]["arquivo"] == "a.csv"
    assert dados["campanha_b"]["arquivo"] == "b.csv"
    assert isinstance(dados["mensagem"], str)


def test_ct_i18_comparar_sem_a_segunda_planilha(cliente, csv_valido):
    """CT-I18: enviar so uma planilha em /comparar e recusado (422)."""
    resposta = cliente.post("/comparar", files={"campanha_a": _arquivo(csv_valido)})
    assert resposta.status_code == 422


def test_ct_i19_modelo_de_planilha_via_http(cliente):
    """CT-I19: GET /modelo-planilha entrega um CSV para download."""
    resposta = cliente.get("/modelo-planilha")
    assert resposta.status_code == 200
    assert resposta.headers["content-type"].startswith("text/csv")
    assert "attachment" in resposta.headers["content-disposition"]
    assert resposta.text.splitlines()[0].startswith("Age,Gender")


def test_ct_i20_cors_permite_o_site(cliente):
    """CT-I20: o site (localhost:5173) pode chamar a API (CORS)."""
    resposta = cliente.options("/analisar", headers={
        "Origin": ORIGEM_SITE, "Access-Control-Request-Method": "POST"})
    assert resposta.status_code == 200
    assert resposta.headers["access-control-allow-origin"] == ORIGEM_SITE


def test_ct_i21_cors_bloqueia_outro_site(cliente):
    """CT-I21: um site desconhecido nao e liberado pelo CORS."""
    resposta = cliente.options("/analisar", headers={
        "Origin": "http://site-desconhecido.com", "Access-Control-Request-Method": "POST"})
    assert "access-control-allow-origin" not in resposta.headers
