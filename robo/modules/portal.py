from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions  as EC
from selenium.webdriver.common.action_chains import ActionChains
USUARIO_PORTAL = "robo.contas"
SENHA_PORTAL = "Rpa@2026"

def inicia_selenium():
    options = Options()
    driver = webdriver.Chrome(options=options)
    driver.get ("http://localhost:8000/portal/login.html")
    wait = WebDriverWait(driver, 10)

    wait.until(EC.element_to_be_clickable)(By.ID,"usuario").send_keys(USUARIO_PORTAL)
    wait.until(EC.element_to_be_clickable)(By.ID,"senha").send_keys(SENHA_PORTAL)

