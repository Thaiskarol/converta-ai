"""
Testes de SISTEMA automatizados (Selenium WebDriver) — Converta AI

Testam o fluxo completo pelo navegador: tela (React) -> API (FastAPI) -> modelo -> tela.

PRÉ-REQUISITOS (dois terminais abertos ANTES de rodar o pytest):
  Terminal 1 (backend):   cd backend  &&  uvicorn app:app --port 8000
  Terminal 2 (frontend):  cd frontend &&  npm run dev          (abre em http://localhost:5173)

RODAR (na pasta raiz do projeto, onde ficam backend/ frontend/ ia/):
  pip install -r tests_sistema/requirements-sistema.txt
  pytest tests_sistema -v

EVIDÊNCIAS: cada teste salva capturas de tela em tests_sistema/evidencias/
(sempre uma "final", mesmo que o teste falhe).

VARIÁVEIS OPCIONAIS:
  HEADLESS=1        roda sem abrir a janela do navegador
  BROWSER=edge      usa o Edge em vez do Chrome
  FRONT_URL / API_URL   mudam os endereços padrão
"""
import csv
import os
import re
import urllib.request
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

RAIZ = Path(__file__).resolve().parent.parent
EVIDENCIAS = Path(__file__).resolve().parent / "evidencias"
CAMPANHA_A = RAIZ / "ia" / "exemplos" / "campanha_A.csv"
CAMPANHA_B = RAIZ / "ia" / "exemplos" / "campanha_B.csv"

FRONT_URL = os.getenv("FRONT_URL", "http://localhost:5173")  # porta liberada no CORS
API_URL = os.getenv("API_URL", "http://localhost:8000")
ESPERA = 60  # segundos (a análise chama o modelo real)

COLUNAS = ["Age", "Gender", "Income", "CampaignChannel", "CampaignType", "AdSpend",
           "ClickThroughRate", "WebsiteVisits", "PagesPerVisit", "TimeOnSite",
           "SocialShares", "EmailOpens", "EmailClicks", "PreviousPurchases", "LoyaltyPoints"]
LINHA_VALIDA = {
    "Age": 35, "Gender": "Female", "Income": 60000, "CampaignChannel": "Social Media",
    "CampaignType": "Conversion", "AdSpend": 5000, "ClickThroughRate": 0.15,
    "WebsiteVisits": 25, "PagesPerVisit": 5.5, "TimeOnSite": 7.5, "SocialShares": 50,
    "EmailOpens": 10, "EmailClicks": 5, "PreviousPurchases": 5, "LoyaltyPoints": 2500,
}


# ---------------------------------------------------------------
# Infraestrutura: servidores, navegador, evidências
# ---------------------------------------------------------------
def _no_ar(url: str) -> bool:
    try:
        urllib.request.urlopen(url, timeout=5)
        return True
    except Exception:
        return False


@pytest.fixture(scope="session", autouse=True)
def servidores_no_ar():
    faltando = []
    if not _no_ar(API_URL + "/"):
        faltando.append(f"backend em {API_URL}  ->  cd backend && uvicorn app:app --port 8000")
    if not _no_ar(FRONT_URL):
        faltando.append(f"frontend em {FRONT_URL}  ->  cd frontend && npm run dev")
    if faltando:
        pytest.exit("Suba os servidores antes de rodar os testes:\n  - " + "\n  - ".join(faltando),
                    returncode=2)


@pytest.fixture
def driver(request):
    EVIDENCIAS.mkdir(exist_ok=True)
    if os.getenv("BROWSER", "chrome").lower() == "edge":
        opcoes = webdriver.EdgeOptions()
        navegador = webdriver.Edge
    else:
        opcoes = webdriver.ChromeOptions()
        navegador = webdriver.Chrome
    if os.getenv("HEADLESS") == "1":
        opcoes.add_argument("--headless=new")
    opcoes.add_argument("--window-size=1366,900")
    d = navegador(options=opcoes)  # o Selenium Manager baixa o driver sozinho
    yield d
    # evidência final: sempre tirada, passando ou falhando
    d.save_screenshot(str(EVIDENCIAS / f"{request.node.name}__final.png"))
    d.quit()


def print_tela(driver, nome: str):
    EVIDENCIAS.mkdir(exist_ok=True)
    driver.save_screenshot(str(EVIDENCIAS / f"{nome}.png"))


def esperar(driver, condicao, tempo=ESPERA):
    return WebDriverWait(driver, tempo).until(condicao)


def visivel(driver, css: str):
    return esperar(driver, EC.visibility_of_element_located((By.CSS_SELECTOR, css)))


def abrir(driver, rota: str):
    driver.get(FRONT_URL + rota)


def anexar(driver, caminho: Path, indice: int = 0):
    """Seleciona um arquivo no <input type=file> (que é 'hidden' na tela)."""
    campos = driver.find_elements(By.CSS_SELECTOR, "input[type=file]")
    campo = campos[indice]
    driver.execute_script("arguments[0].hidden = false; arguments[0].style.display = 'block';", campo)
    campo.send_keys(str(caminho))


def clicar_botao(driver, texto: str):
    botao = esperar(driver, EC.element_to_be_clickable(
        (By.XPATH, f"//button[contains(normalize-space(.), '{texto}')]")))
    botao.click()


def numero(texto: str) -> float:
    """'1.200' -> 1200 | '16,8%' -> 16.8 (formato pt-BR)."""
    limpo = re.sub(r"[^\d,.-]", "", texto).replace(".", "").replace(",", ".")
    return float(limpo)


def metrica(driver, rotulo: str) -> float:
    xpath = (f"//article[contains(@class,'metric-card')][.//span[normalize-space()='{rotulo}']]//strong")
    return numero(driver.find_element(By.XPATH, xpath).text)


def criar_csv(pasta: Path, nome: str, linhas: list) -> Path:
    caminho = pasta / nome
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS)
        w.writeheader()
        w.writerows(linhas)
    return caminho


def linhas_com(n: int, **alteracoes) -> list:
    return [{**LINHA_VALIDA, **alteracoes} for _ in range(n)]


def mensagem_de_erro(driver) -> str:
    return visivel(driver, ".error-message").text


# ===============================================================
# CENÁRIO 1 — A página inicial carrega com título e objetivo
# ===============================================================
def test_st01_pagina_inicial_carrega_com_titulo_e_objetivo(driver):
    abrir(driver, "/")
    titulo = visivel(driver, "h1")

    assert "converta" in driver.title.lower()
    assert "Decisões melhores" in titulo.text                      # título/objetivo
    assert "risco" in visivel(driver, ".hero p").text.lower()      # descrição do objetivo
    assert driver.find_element(By.XPATH, "//button[contains(., 'Analisar campanha')]").is_displayed()
    assert driver.find_element(By.XPATH, "//button[contains(., 'Comparar campanhas')]").is_displayed()
    print_tela(driver, "st01_home")

    # os botões levam às telas certas
    clicar_botao(driver, "Analisar campanha")
    esperar(driver, EC.url_contains("/corrigir"))
    assert visivel(driver, "h1").text == "Corrigir campanha"
    print_tela(driver, "st01_home_para_corrigir")


# ===============================================================
# CENÁRIO 2 — Caminho feliz: entrada válida -> resultado claro
# ===============================================================
def test_st02_caminho_feliz_analisar_campanha(driver):
    abrir(driver, "/corrigir")
    anexar(driver, CAMPANHA_A)
    visivel(driver, ".selected-file")
    assert "campanha_A.csv" in driver.find_element(By.CSS_SELECTOR, ".selected-file").text
    print_tela(driver, "st02_arquivo_selecionado")

    clicar_botao(driver, "Analisar campanha")
    esperar(driver, EC.url_contains("/resultados"))
    assert visivel(driver, "h1").text == "Resultado da análise"
    visivel(driver, ".metrics-grid")

    total = metrica(driver, "Clientes analisados")
    em_risco = metrica(driver, "Em risco de não conversão")
    sem_alerta = metrica(driver, "Sem alerta de risco")
    pct = metrica(driver, "Percentual em risco")

    assert total == 250                                   # planilha tem 250 clientes
    assert em_risco + sem_alerta == total                 # números coerentes
    assert pct == pytest.approx(em_risco / total * 100, abs=0.1)
    texto = driver.find_element(By.CSS_SELECTOR, ".results-content").text
    assert "campanha_A.csv" in texto
    assert re.search(r"nível de risco\s+(baixo|moderado|alto)", texto)
    assert "estimativa de risco" in texto                 # aviso de estimativa
    print_tela(driver, "st02_resultado")


def test_st03_caminho_feliz_comparar_campanhas(driver):
    abrir(driver, "/comparar")
    anexar(driver, CAMPANHA_A, indice=0)
    anexar(driver, CAMPANHA_B, indice=1)
    esperar(driver, lambda d: len(d.find_elements(By.CSS_SELECTOR, ".selected-file")) == 2)
    print_tela(driver, "st03_duas_planilhas")

    clicar_botao(driver, "Comparar campanhas")
    esperar(driver, EC.url_contains("/comparar/resultados"))
    assert visivel(driver, "h1").text == "Comparação de campanhas"

    corpo = driver.find_element(By.TAG_NAME, "body").text
    assert "CAMPANHA A" in corpo and "CAMPANHA B" in corpo
    assert "campanha_A.csv" in corpo and "campanha_B.csv" in corpo
    assert re.search(r"Diferença de [\d,.]+ pontos percentuais", corpo)

    conclusao = driver.find_element(By.CSS_SELECTOR, ".comparison-conclusion").text
    assert ("apresenta indicadores mais favoráveis" in conclusao
            or "As campanhas têm risco parecido" in conclusao)
    print_tela(driver, "st03_comparacao")


# ===============================================================
# CENÁRIO 3 — Caso inválido: mensagem de erro, sem quebrar
# ===============================================================
def test_st04_invalido_arquivo_nao_suportado(driver, tmp_path):
    pdf = tmp_path / "dados.pdf"
    pdf.write_bytes(b"%PDF-1.4 conteudo qualquer")

    abrir(driver, "/corrigir")
    anexar(driver, pdf)

    assert "Formato inválido" in mensagem_de_erro(driver)
    assert driver.find_elements(By.CSS_SELECTOR, ".selected-file") == []   # arquivo descartado
    assert not driver.find_element(By.CSS_SELECTOR, ".analyze-button").is_enabled()
    assert visivel(driver, "h1").text == "Corrigir campanha"               # tela não quebrou
    print_tela(driver, "st04_formato_invalido")


def test_st05_invalido_campo_vazio_botao_desabilitado(driver):
    abrir(driver, "/corrigir")
    assert not visivel(driver, ".analyze-button").is_enabled()
    print_tela(driver, "st05_corrigir_sem_arquivo")

    abrir(driver, "/comparar")
    anexar(driver, CAMPANHA_A, indice=0)                    # só a campanha A
    visivel(driver, ".selected-file")
    assert not driver.find_element(By.CSS_SELECTOR, ".compare-button").is_enabled()
    print_tela(driver, "st05_comparar_so_uma")


def test_st06_invalido_planilha_sem_coluna_mostra_erro_e_permite_recuperar(driver, tmp_path):
    """Erro 400 vindo da API aparece na tela; depois um arquivo válido funciona."""
    sem_income = [{k: v for k, v in l.items() if k != "Income"} for l in linhas_com(3)]
    ruim = tmp_path / "sem_income.csv"
    with open(ruim, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[c for c in COLUNAS if c != "Income"])
        w.writeheader()
        w.writerows(sem_income)

    abrir(driver, "/corrigir")
    anexar(driver, ruim)
    clicar_botao(driver, "Analisar campanha")

    erro = mensagem_de_erro(driver)
    assert "Income" in erro and "colunas faltando" in erro
    assert "/corrigir" in driver.current_url                # continua na tela de envio
    print_tela(driver, "st06_erro_coluna_ausente")

    # recuperação: a aplicação não quebrou
    anexar(driver, CAMPANHA_A)
    clicar_botao(driver, "Analisar campanha")
    esperar(driver, EC.url_contains("/resultados"))
    assert visivel(driver, "h1").text == "Resultado da análise"


def test_st07_invalido_categoria_fora_da_lista(driver, tmp_path):
    ruim = criar_csv(tmp_path, "genero_invalido.csv", linhas_com(3, Gender="Other"))
    abrir(driver, "/corrigir")
    anexar(driver, ruim)
    clicar_botao(driver, "Analisar campanha")

    erro = mensagem_de_erro(driver)
    assert "Gender" in erro and "Use apenas" in erro
    assert visivel(driver, "h1").text == "Corrigir campanha"
    print_tela(driver, "st07_categoria_invalida")


def test_st08_invalido_comparar_com_uma_planilha_ruim(driver, tmp_path):
    ruim = criar_csv(tmp_path, "canal_invalido.csv", linhas_com(3, CampaignChannel="TikTok"))
    abrir(driver, "/comparar")
    anexar(driver, CAMPANHA_A, indice=0)
    anexar(driver, ruim, indice=1)
    clicar_botao(driver, "Comparar campanhas")

    erro = mensagem_de_erro(driver)
    assert "canal_invalido.csv" in erro and "CampaignChannel" in erro
    assert "/comparar" in driver.current_url and "resultados" not in driver.current_url
    print_tela(driver, "st08_comparar_erro")


# ===============================================================
# CENÁRIO 4 — Borda: limites do plano (seção 8.2: ler_planilha, 0 · 1 · 2 linhas)
# ===============================================================
@pytest.mark.parametrize("qtd_linhas", [1, 2])
def test_st09_borda_planilha_com_minimo_de_linhas_e_aceita(driver, tmp_path, qtd_linhas):
    arquivo = criar_csv(tmp_path, f"{qtd_linhas}_linha.csv", linhas_com(qtd_linhas))
    abrir(driver, "/corrigir")
    anexar(driver, arquivo)
    clicar_botao(driver, "Analisar campanha")

    esperar(driver, EC.url_contains("/resultados"))
    visivel(driver, ".metrics-grid")
    assert metrica(driver, "Clientes analisados") == qtd_linhas
    assert (metrica(driver, "Em risco de não conversão")
            + metrica(driver, "Sem alerta de risco")) == qtd_linhas
    print_tela(driver, f"st09_borda_{qtd_linhas}_linha")


def test_st10_borda_zero_linhas_validas_e_recusado(driver, tmp_path):
    arquivo = criar_csv(tmp_path, "zero_validas.csv", linhas_com(2, Age="abc"))
    abrir(driver, "/corrigir")
    anexar(driver, arquivo)
    clicar_botao(driver, "Analisar campanha")

    assert "nenhuma linha válida" in mensagem_de_erro(driver)
    assert visivel(driver, "h1").text == "Corrigir campanha"
    print_tela(driver, "st10_borda_zero_linhas")


def test_st11_borda_campanhas_iguais_dao_empate_tecnico(driver):
    """Diferença 0 pp (< margem de 2 pp): a tela deve mostrar empate técnico."""
    abrir(driver, "/comparar")
    anexar(driver, CAMPANHA_A, indice=0)
    anexar(driver, CAMPANHA_A, indice=1)
    esperar(driver, lambda d: len(d.find_elements(By.CSS_SELECTOR, ".selected-file")) == 2)
    clicar_botao(driver, "Comparar campanhas")

    esperar(driver, EC.url_contains("/comparar/resultados"))
    conclusao = visivel(driver, ".comparison-conclusion").text
    assert "As campanhas têm risco parecido" in conclusao
    assert "Empate técnico" in conclusao
    assert "Diferença de 0 pontos percentuais" in driver.find_element(By.TAG_NAME, "body").text
    print_tela(driver, "st11_empate_tecnico")


# ===============================================================
# EXTRA — Navegação e rotas
# ===============================================================
def test_st12_acesso_direto_e_rota_inexistente_redirecionam(driver):
    abrir(driver, "/resultados")                  # sem análise prévia
    esperar(driver, EC.url_contains("/corrigir"))
    assert visivel(driver, "h1").text == "Corrigir campanha"

    abrir(driver, "/comparar/resultados")         # sem comparação prévia
    esperar(driver, lambda d: "resultados" not in d.current_url)
    assert driver.current_url.rstrip("/").endswith("/comparar")

    abrir(driver, "/rota-que-nao-existe")
    esperar(driver, lambda d: d.current_url.rstrip("/") == FRONT_URL.rstrip("/"))
    print_tela(driver, "st12_redirecionamento")