import pandas as pd
import re
LIMITE_ALCADA = 10000.00

def limpador_valor (valor):
    lista_nova = []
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
                lista_nova.append("AUDITORIA")
            if float(valor_atual) < 0:
                lista_nova.append("ERRO_CRITICO")
                break

        lista_nova.append(f"{float(valor_atual):,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    return lista_nova

def validador_de_cnpj(cnpj):
    lista_nova = []
    quantidade = len(cnpj)
    for i in range(quantidade):
        cnpj_limpo = cnpj[i].replace(".", "").replace("-", "").replace("/", "").strip()
        if len(cnpj_limpo) != 14:
            validador_de_cnpj(cnpj[i + 1:])
            lista_nova.append(f"{cnpj_limpo}Rejeitado Cadastro")
            break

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
        else:
            lista_nova.append(f"{cnpj_limpo} Rejeitado Cadastro")
    return lista_nova
        


def leitor_de_data(data):
    lista_nova = []
    for i in range(len(data)): 
        if len(data[i]) != 8:
            lista_nova.append("Data inválida")
            continue
        if data[i][4:5] == "-":
            data = re.sub(r"[^0-9]", "", data[i])
            lista_nova.append(f"{data[6:8]}/{data[4:6]}/{data[0:4]}")
        data = re.sub(r"[^0-9]", "", data[i])
        lista_nova.append(f"{data[0:2]}/{data[2:4]}/{data[4:8]}")
    return lista_nova



