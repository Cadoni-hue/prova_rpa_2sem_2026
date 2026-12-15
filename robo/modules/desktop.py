import pyautogui as py
import pandas as pd
import re
py.FAILSAFE = True
py.PAUSE = 1.5
caminho = "/home/cadoni/Area de trabalho/prova_rpa_2sem_2026/robo/saida/lote_resultado.csv"

def converte_valor(valor): 
    valor = valor.replace('.','')
    return valor

def py_autogui():
    documentos = pd.read_csv(caminho, sep=',')
    py.hotkey('ctrl','alt','t')
    py.write("cd Area\ de\ trabalho/prova_rpa_2sem_2026/")
    py.press('enter')
    py.write("python3 sistema/erp_desktop.py")
    py.press("enter")
    for i in range(len(documentos['cnpj'])):
        py.write(documentos['id'][i])
        py.press('tab')
        py.write(documentos['cnpj'][i])
        py.press('tab')
        py.write(converte_valor(documentos['valor'][i]))
        py.press('tab')
        py.write(documentos['vencimento'][i])
        py.press('tab')
        py.press('enter')
        py.press('enter')
        py.press('tab')