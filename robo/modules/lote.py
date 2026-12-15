import pandas as pd
import re
import logging
from leitor_de_lotes import limpador_valor, validador_de_cnpj, leitor_de_data

caminho = "/home/cadoni/Area de trabalho/prova_rpa_2sem_2026/dados/lotes"
caminho_excel = "/home/cadoni/Area de trabalho/prova_rpa_2sem_2026/dados/fornecedores.xlsx"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)
lista_final = []
def validador(caminho_excel,cnpjs_fornecedores):
    excel = pd.read_excel(caminho_excel)
    cnpj = excel["documento"]
    for i in cnpjs_fornecedores:
        cnpjs_fornecedores[i] == cnpj[i]
        

def formatador_cnpj(cnpj):
        cnpj_limpo = re.sub(r"[^0-9]", "", cnpj)
        if len(cnpj_limpo) == 14:
            cnpj_formatado = f"{cnpj_limpo[:2]}.{cnpj_limpo[2:5]}.{cnpj_limpo[5:8]}/{cnpj_limpo[8:12]}-{cnpj_limpo[12:]}"
        return cnpj_formatado

def inicia_script():    
    for i in range(1, 4):
        lotes = pd.read_csv(f"{caminho}/lote_0{i}.csv", sep=";")
        cnpjs_fornecedores = validador_de_cnpj(lotes[f"cnpj_fornecedor"].to_list())
        valores = limpador_valor(lotes["valor"].to_list())
        vencimentos = leitor_de_data(lotes["vencimento"].to_list())

        lista_final.append(
            pd.DataFrame({
                "lote": f"lote_0{i}",
                "id": lotes["id_pagamento"].to_list(),
                "cnpj": cnpjs_fornecedores,
                "valor": valores,
                "vencimento": vencimentos
                })
        )
    df = pd.concat(lista_final, ignore_index=True)
    df.to_csv(
        "robo/saida/lote_resultado.csv",
        columns=["lote","id","cnpj","valor","vencimento"]

    )