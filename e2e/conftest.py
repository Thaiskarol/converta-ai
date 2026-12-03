"""
conftest.py (testes de sistema / ponta a ponta) - Converta AI

Os testes abrem o Chrome de verdade com o Selenium e usam o site como um
usuario usaria. Para isso, a API e o site precisam estar LIGADOS antes.
"""
import os
import urllib.request
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

URL_SITE = "http://localhost:5173"
URL_API = "http://localhost:8000"

RAIZ = Path(__file__).resolve().parent.parent
EXEMPLOS = RAIZ / "ia" / "exemplos"          # campanha_A.csv e campanha_B.csv
EVIDENCIAS = Path(__file__).resolve().parent / "evidencias"


def _no_ar(url):
    try:
        urllib.request.urlopen(url, timeout=3)
        return True
    except Exception:
        return False


@pytest.fixture(scope="session", autouse=True)
def servidores_ligados():
    """Confere se a API (8000) e o site (5173) estao ligados antes de testar."""
    faltando = []
    if not _no_ar(URL_API):
        faltando.append(
            f"- API fora do ar ({URL_API}). Em OUTRO terminal, na pasta backend, rode:\n"
            "    py -3.13 -m uvicorn app:app --port 8000")
    if not _no_ar(URL_SITE):
        faltando.append(
            f"- Site fora do ar ({URL_SITE}). Em OUTRO terminal, na pasta frontend, rode:\n"
            "    npm install   (so na primeira vez)\n"
            "    npm run dev")
    if faltando:
        pytest.exit("\n\nLigue o sistema antes de rodar os testes:\n" + "\n".join(faltando) + "\n",
                    returncode=2)


@pytest.fixture
def driver():
    """Abre o Chrome para o teste e fecha no final.
    Para rodar sem abrir a janela: defina HEADLESS=1 (ex.: $env:HEADLESS=1 no PowerShell)."""
    opcoes = Options()
    opcoes.add_argument("--window-size=1280,1000")
    opcoes.add_experimental_option("excludeSwitches", ["enable-logging"])
    if os.environ.get("HEADLESS") == "1":
        opcoes.add_argument("--headless=new")
    navegador = webdriver.Chrome(options=opcoes)   # o Selenium baixa o chromedriver sozinho
    yield navegador
    navegador.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Tira um print da tela no fim de cada teste (evidencia de execucao / defeito)."""
    resultado = yield
    relatorio = resultado.get_result()
    if relatorio.when == "call":
        navegador = item.funcargs.get("driver")
        if navegador is not None:
            EVIDENCIAS.mkdir(exist_ok=True)
            status = "FALHOU" if relatorio.failed else "OK"
            try:
                navegador.save_screenshot(str(EVIDENCIAS / f"{item.name}_{status}.png"))
            except Exception:
                pass
