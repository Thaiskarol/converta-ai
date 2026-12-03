"""
Testes de SISTEMA (ponta a ponta) - Converta AI
Ferramenta: Selenium + pytest.

Fluxo real: navegador -> site (React) -> API (FastAPI) -> modelo de IA -> tela de resultado.
Os codigos CT-Sxx ligam cada teste ao caso de teste do Plano de Teste.
"""
import re
import urllib.request

import pandas as pd
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from conftest import EXEMPLOS, URL_SITE

TEMPO_IA = 60   # segundos: a analise pode demorar um pouco


# ---------------------------------------------------------------
# Funcoes de apoio (o "controle remoto" do site)
# ---------------------------------------------------------------
def esperar(driver, tempo=15):
    return WebDriverWait(driver, tempo)


def clicar(driver, by, seletor):
    esperar(driver).until(EC.element_to_be_clickable((by, seletor))).click()


def clicar_botao_com_texto(driver, texto):
    clicar(driver, By.XPATH, f"//button[contains(normalize-space(.), '{texto}')]")


def enviar_arquivo(driver, caminho, indice=0):
    """Escolhe um arquivo no campo de upload (que e escondido no site)."""
    esperar(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']")))
    campo = driver.find_elements(By.CSS_SELECTOR, "input[type='file']")[indice]
    driver.execute_script(
        "arguments[0].removeAttribute('hidden'); arguments[0].style.display='block';", campo)
    campo.send_keys(str(caminho))


def esperar_titulo(driver, texto, tempo=15):
    esperar(driver, tempo).until(EC.text_to_be_present_in_element((By.TAG_NAME, "h1"), texto))


def numero(texto):
    """'1.250' -> 1250"""
    return int(re.sub(r"\D", "", texto))


def porcentagem(texto):
    """'24,5%' -> 24.5"""
    return float(texto.replace("%", "").replace(",", ".").strip())


def abrir_corrigir(driver):
    driver.get(URL_SITE)
    clicar_botao_com_texto(driver, "Analisar campanha")
    esperar_titulo(driver, "Corrigir campanha")


def abrir_comparar(driver):
    driver.get(URL_SITE)
    clicar_botao_com_texto(driver, "Comparar campanhas")
    esperar_titulo(driver, "Comparar campanhas")


def mensagem_de_erro(driver):
    return esperar(driver, TEMPO_IA).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".error-message"))).text


# ---------------------------------------------------------------
# Navegacao
# ---------------------------------------------------------------
def test_ct_s01_home_carrega(driver):
    """CT-S01: a pagina inicial abre com as duas opcoes."""
    driver.get(URL_SITE)
    esperar_titulo(driver, "Decisões melhores")
    assert driver.title == "converta-ai"
    textos = driver.find_element(By.TAG_NAME, "body").text
    assert "Corrigir campanha" in textos
    assert "Comparar campanhas" in textos


def test_ct_s02_navegar_e_voltar(driver):
    """CT-S02: da home vai para 'Corrigir campanha' e o botao Voltar retorna."""
    abrir_corrigir(driver)
    assert driver.current_url.endswith("/corrigir")
    assert not driver.find_element(By.CSS_SELECTOR, "button.analyze-button").is_enabled()

    clicar(driver, By.CSS_SELECTOR, ".back-button")
    esperar_titulo(driver, "Decisões melhores")
    assert driver.current_url.rstrip("/") == URL_SITE


@pytest.mark.parametrize("rota, destino", [
    ("/resultados", "/corrigir"),
    ("/comparar/resultados", "/comparar"),
    ("/pagina-que-nao-existe", "/"),
])
def test_ct_s03_rotas_sem_dados_redirecionam(driver, rota, destino):
    """CT-S03: abrir uma pagina de resultado sem analisar antes volta para o envio."""
    driver.get(URL_SITE + rota)
    esperar(driver).until(lambda d: d.current_url.rstrip("/") == (URL_SITE + destino).rstrip("/"))


def test_ct_s04_modelo_de_planilha_disponivel_para_download():
    """CT-S04: os dois modelos de planilha do site estao disponiveis."""
    for arquivo in ["modelo-converta-ai.xlsx", "modelo-converta-ai-instrucoes.xlsx"]:
        with urllib.request.urlopen(f"{URL_SITE}/{arquivo}", timeout=10) as resposta:
            assert resposta.status == 200, arquivo


# ---------------------------------------------------------------
# Fluxo principal: analisar uma campanha
# ---------------------------------------------------------------
def test_ct_s05_analisar_campanha_fluxo_completo(driver):
    """CT-S05: envia campanha_A.csv e confere o diagnostico na tela."""
    total_esperado = len(pd.read_csv(EXEMPLOS / "campanha_A.csv"))

    abrir_corrigir(driver)
    enviar_arquivo(driver, EXEMPLOS / "campanha_A.csv")

    esperar(driver).until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".selected-file")))
    assert "campanha_A.csv" in driver.find_element(By.CSS_SELECTOR, ".selected-file").text

    clicar(driver, By.CSS_SELECTOR, "button.analyze-button")
    esperar_titulo(driver, "Resultado da análise", TEMPO_IA)

    valores = [e.text for e in driver.find_elements(By.CSS_SELECTOR, ".metric-card strong")]
    assert len(valores) == 4
    clientes, em_risco, sem_alerta = numero(valores[0]), numero(valores[1]), numero(valores[2])
    pct = porcentagem(valores[3])

    assert clientes == total_esperado
    assert em_risco + sem_alerta == clientes
    assert pct == pytest.approx(round(em_risco / clientes * 100, 1), abs=0.05)

    corpo = driver.find_element(By.TAG_NAME, "body").text
    assert "campanha_A.csv" in corpo
    assert "nível de risco" in corpo
    assert len(driver.find_elements(By.CSS_SELECTOR, ".action-card")) >= 1


# ---------------------------------------------------------------
# Fluxo principal: comparar duas campanhas
# ---------------------------------------------------------------
def test_ct_s06_comparar_campanhas_fluxo_completo(driver):
    """CT-S06: envia campanha A e B e confere se a recomendacao bate com os percentuais."""
    abrir_comparar(driver)
    enviar_arquivo(driver, EXEMPLOS / "campanha_A.csv", indice=0)
    enviar_arquivo(driver, EXEMPLOS / "campanha_B.csv", indice=1)

    esperar(driver).until(lambda d: len(d.find_elements(By.CSS_SELECTOR, ".selected-file")) == 2)
    clicar(driver, By.CSS_SELECTOR, "button.compare-button")
    esperar_titulo(driver, "Comparação de campanhas", TEMPO_IA)

    cabecalhos = driver.find_elements(By.CSS_SELECTOR, ".risk-comparison-heading")
    assert len(cabecalhos) == 2
    pa, pb = (porcentagem(c.find_elements(By.TAG_NAME, "strong")[1].text) for c in cabecalhos)

    conclusao = driver.find_element(By.CSS_SELECTOR, ".comparison-conclusion h2").text
    if abs(pa - pb) < 2:
        assert "risco parecido" in conclusao
    else:
        melhor = "A" if pa < pb else "B"
        assert f"Campanha {melhor}" in conclusao

    assert "pontos percentuais" in driver.find_element(
        By.CSS_SELECTOR, ".comparison-difference").text
    assert len(driver.find_elements(By.CSS_SELECTOR, ".comparison-card")) == 2


# ---------------------------------------------------------------
# Erros (o usuario envia algo errado)
# ---------------------------------------------------------------
def test_ct_s07_arquivo_com_formato_invalido(driver, tmp_path):
    """CT-S07: um .txt e recusado pelo site, sem chamar a API."""
    arquivo = tmp_path / "dados.txt"
    arquivo.write_text("isto nao e uma planilha")

    abrir_corrigir(driver)
    enviar_arquivo(driver, arquivo)

    assert "Formato inválido" in mensagem_de_erro(driver)
    assert driver.find_elements(By.CSS_SELECTOR, ".selected-file") == []
    assert not driver.find_element(By.CSS_SELECTOR, "button.analyze-button").is_enabled()


def test_ct_s08_planilha_com_coluna_faltando(driver, tmp_path):
    """CT-S08: a API recusa a planilha sem a coluna Income e o site mostra o erro."""
    arquivo = tmp_path / "sem_income.csv"
    pd.read_csv(EXEMPLOS / "campanha_A.csv").drop(columns=["Income"]).to_csv(arquivo, index=False)

    abrir_corrigir(driver)
    enviar_arquivo(driver, arquivo)
    esperar(driver).until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".selected-file")))
    clicar(driver, By.CSS_SELECTOR, "button.analyze-button")

    erro = mensagem_de_erro(driver)
    assert "colunas faltando" in erro
    assert "Income" in erro
    assert driver.current_url.endswith("/corrigir")        # continua no formulario


def test_ct_s09_planilha_com_valor_invalido(driver, tmp_path):
    """CT-S09: canal de campanha desconhecido gera erro claro na tela."""
    arquivo = tmp_path / "canal_errado.csv"
    df = pd.read_csv(EXEMPLOS / "campanha_A.csv")
    df.loc[0, "CampaignChannel"] = "TikTok"
    df.to_csv(arquivo, index=False)

    abrir_corrigir(driver)
    enviar_arquivo(driver, arquivo)
    esperar(driver).until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".selected-file")))
    clicar(driver, By.CSS_SELECTOR, "button.analyze-button")

    erro = mensagem_de_erro(driver)
    assert "valores inválidos em CampaignChannel" in erro
    assert "TikTok" in erro


# ---------------------------------------------------------------
# Excel com varias abas (modelo com instrucoes)
# ---------------------------------------------------------------
def test_ct_s10_excel_com_aba_de_instrucoes(driver, tmp_path):
    """CT-S10: .xlsx com aba de instrucoes + aba de dados e analisado normalmente."""
    arquivo = tmp_path / "modelo_preenchido.xlsx"
    dados = pd.read_csv(EXEMPLOS / "campanha_A.csv").head(20)
    with pd.ExcelWriter(arquivo, engine="openpyxl") as escritor:
        pd.DataFrame({"Coluna": ["Age"], "Significado": ["Idade"]}).to_excel(
            escritor, sheet_name="Instruções de preenchimento", index=False)
        dados.to_excel(escritor, sheet_name="Preencher planilha", index=False)

    abrir_corrigir(driver)
    enviar_arquivo(driver, arquivo)
    esperar(driver).until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".selected-file")))
    clicar(driver, By.CSS_SELECTOR, "button.analyze-button")
    esperar_titulo(driver, "Resultado da análise", TEMPO_IA)

    primeiro_card = driver.find_elements(By.CSS_SELECTOR, ".metric-card strong")[0].text
    assert numero(primeiro_card) == 20
