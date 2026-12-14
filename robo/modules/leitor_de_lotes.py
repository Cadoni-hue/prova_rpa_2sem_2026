import pandas as pd
import re


def limpador_valor (valor):
    if valor == "nan" or valor is None:
        return None

    valor = str(valor).replace("R$", "").replace(" ", "")
    valor = valor.strip()
    
    if "," in valor and "." in valor:
        if valor.rfind(",") > valor.rfind("."):
            valor = valor.replace(".", "")
            valor = valor.replace(",", ".")
        else:
            valor = valor.replace(",", "")

    elif "," in valor:
        valor = valor.replace(",", ".")
    return (f"{float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))

def validador_de_cnpj(cnpj):
    
    peso01 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    peso02 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    # calculo do peso 1
    for numero in range(12):
        soma = sum(int(cnpj[numero]) * peso01[numero] for numero in range(12))
    resto = soma % 11
    if resto == 0 or resto == 1:
        digito01 = 0
    else:
        digito01 = 11 - resto
    # calculo do peso 2
    for numero in range(13):
        soma = sum(int(cnpj[numero]) * peso02[numero] for numero in range(13))
    resto = soma % 11
    if resto == 0 or resto == 1:
        digito02 = 0
    else:
            digito02 = 11 - resto
    cnpj_validador = f"{digito01}{digito02}"
    print(cnpj_validador)
    if cnpj[-2:] == f"{digito01}{digito02}":
        return True
    return False


def leitor_de_data(data):
    if len(data) != 8:
        return None
    if data[4:5] == "-":
        data = re.sub(r"[^0-9]", "", data)
        return f"{data[6:8]}/{data[4:6]}/{data[0:4]}"
    data = re.sub(r"[^0-9]", "", data)
    return f"{data[0:2]}/{data[2:4]}/{data[4:8]}"




caminho = "/home/cadoni/Area de trabalho/prova_rpa_2sem_2026/dados/lotes"
for i in range(1, 4):
    globals()[f'lote_{i}'] = pd.read_csv(f"{caminho}/lote_0{i}.csv", sep=";")
    cnpj = lote_1["cnpj_fornecedor"].to_list()

for cnpjs in range(len(cnpj)):
    cnpj_limpo = cnpj[cnpjs]
    cnpj_limpo = cnpj_limpo.replace(".", "").replace("-", "").replace("/", "").strip()
    if len(cnpj_limpo) != 14:
        print(f"{cnpj_limpo} é inválido")
        continue

    if validador_de_cnpj(cnpj_limpo) == True:
        print(f"{cnpj_limpo} é válido")
    else:
        print(f"{cnpj_limpo} é inválido")
    

    # Leitor de valores
    valores = lote_1["valor"].to_list()
    
valores = [limpador_valor(str(valor)) for valor in valores]
print(valores)


    # Leitor de datas
datas = lote_1["vencimento"].to_list()
datas = [leitor_de_data(str(data)) for data in datas]
print(datas)