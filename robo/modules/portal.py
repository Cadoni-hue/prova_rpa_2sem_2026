from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

driver = webdriver.Chrome(service=service, options=Options)
driver.get ("http://localhost:8000/portal/login.html")
