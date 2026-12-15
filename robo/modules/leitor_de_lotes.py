import pandas as pd
import re
from config import LIMITE_ALCADA

def limpador_valor (valor):
    lista_nova = []
    STATUS = []
    for i in range(len(valor)):
        valor_atual = valor[i]
        if valor_atual == "nan" or valor_atual is None:
            lista_nova.append("0,00")
            continue

        valor_atual = str(valor_atual).replace("R$", "").replace(" ", "")
        valor_atual = valor_atual.strip()
        
        if "," in valor_atual and "." in valor_atual:
            if valor_atual.rfind(",") > valor_atual.rfind("."):
                valor_atual = valor_atual.replace(".", "")
                valor_atual = valor_atual.replace(",", ".")
            else:
                valor_atual = valor_atual.replace(",", " ")

        elif "," in valor_atual:
            valor_atual = valor_atual.replace(",", ".")
        if float(valor_atual) > LIMITE_ALCADA:
            STATUS.append("AUDITORIA")
            lista_nova.append(f"{float(valor_atual):,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            continue
        if float(valor_atual) < 0:
            STATUS.append("ERRO_CRITICO")
            lista_nova.append(f"{float(valor_atual):,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            continue
        else:
            lista_nova.append(f"{float(valor_atual):,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    return lista_nova

def validador_de_cnpj(cnpj):
    lista_nova = []
    STATUS = []
    quantidade = len(cnpj)
    for i in range(quantidade):
        cnpj_limpo = cnpj[i].replace(".", "").replace("-", "").replace("/", "").strip()
        if len(cnpj_limpo) != 14:
            lista_nova.append(f"{cnpj_limpo}")
            STATUS.append("Rejeitado Cadastro")
            continue

        peso01 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        peso02 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        # calculo do peso 1
        for numero in range(12):
            soma = sum(int(cnpj_limpo[numero]) * peso01[numero] for numero in range(12))
        resto = soma % 11
        if resto == 0 or resto == 1:
            digito01 = 0
        else:
            digito01 = 11 - resto
        # calculo do peso 2
        for numero in range(13):
            soma = sum(int(cnpj_limpo[numero]) * peso02[numero] for numero in range(13))
        resto = soma % 11
        if resto == 0 or resto == 1:
            digito02 = 0
        else:
            digito02 = 11 - resto
        cnpj_validador = f"{digito01}{digito02}"
        if cnpj_limpo[-2:] == f"{cnpj_validador}":
            cnpj_formatado = f"{cnpj_limpo[:2]}.{cnpj_limpo[2:5]}.{cnpj_limpo[5:8]}/{cnpj_limpo[8:12]}-{cnpj_limpo[12:]}"
            lista_nova.append(cnpj_formatado)
            STATUS.append("Aprovado")
        else:
            lista_nova.append(f"{cnpj_limpo}")
            STATUS.append("Rejeitado Cadastro")

    return lista_nova 
        
def data_diferente(data_nova):
    return f"{data_nova[6:8]}/{data_nova[4:6]}/{data_nova[0:4]}"

def leitor_de_data(data):
    lista_nova = []
    quantidade = len(data)
    for i in range(quantidade):
        data_nova = data[i]
        if data[i][4:5] == "-":
            data_nova = re.sub(r"[^0-9]", "", data[i])
            data_nova = data_diferente(data_nova)
            lista_nova.append(data_nova)
            continue
        data_nova = re.sub(r"[^0-9]", "", data[i])
        lista_nova.append( f"{data_nova[0:2]}/{data_nova[2:4]}/{data_nova[4:8]}")
    return lista_nova
