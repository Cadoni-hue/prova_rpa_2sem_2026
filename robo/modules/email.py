import csv
import smtplib
import ssl
from collections import Counter
from datetime import datetime
from email.message import EmailMessage

import pandas as pd

from config import (
    ARQUIVO_LANCAMENTOS, ARQUIVO_LOTE_RESULTADO, ARQUIVO_RELATORIO, ASSUNTO_PREFIXO,
    EMAIL_DESTINATARIO, EMAIL_REMETENTE, SMTP_HOST, SMTP_PORTA, SMTP_SENHA,
    SMTP_USAR_TLS, SMTP_USUARIO,
)

STATUS_PAGAMENTO = [
    "APROVADO", "AUDITORIA", "REJEITADO_CADASTRO", "ERRO_CRITICO", "NAO_PROCESSADO",
]


def contar_pagamentos_por_status():
    with open(ARQUIVO_LOTE_RESULTADO, newline="", encoding="utf-8") as f:
        return Counter(linha["status"] for linha in csv.DictReader(f))


def contar_lancamentos():
    with open(ARQUIVO_LANCAMENTOS, newline="", encoding="utf-8") as f:
        return Counter(linha["status"] for linha in csv.DictReader(f))


def contar_pendencias_e_anomalias():
    abas = pd.read_excel(ARQUIVO_RELATORIO, sheet_name=["pendencias", "anomalias"])
    return len(abas["pendencias"]), abas["anomalias"]["arquivo"].nunique()


def montar_corpo(aprovacoes_portal=None, produtos_catalogo=None):
    pagamentos = contar_pagamentos_por_status()
    lancamentos = contar_lancamentos()
    qtd_pendentes, qtd_com_anomalia = contar_pendencias_e_anomalias()
    qtd_lancadas = lancamentos["LANCADO"] + lancamentos["JA_LANCADO"]

    linhas = ["Resumo da execucao do robo", "", "Pagamentos por status:"]
    linhas += [f"  - {status}: {pagamentos.get(status, 0)}" for status in STATUS_PAGAMENTO]
    linhas += [
        "",
        "Faturas:",
        f"  - Lancadas no ERP: {qtd_lancadas} "
        f"(novas: {lancamentos['LANCADO']}, ja lancadas: {lancamentos['JA_LANCADO']})",
        f"  - Falhas no lancamento: {lancamentos['FALHA']}",
        f"  - Pendentes: {qtd_pendentes}",
        f"  - Com anomalias: {qtd_com_anomalia}",
        "",
        f"Aprovacoes no portal: {'n/d' if aprovacoes_portal is None else aprovacoes_portal}",
        f"Produtos no catalogo: {'n/d' if produtos_catalogo is None else produtos_catalogo}",
        "",
        f"Detalhes no anexo {ARQUIVO_RELATORIO.name}.",
    ]
    return "\n".join(linhas)


def montar_mensagem(aprovacoes_portal=None, produtos_catalogo=None):
    mensagem = EmailMessage()
    mensagem["From"] = EMAIL_REMETENTE
    mensagem["To"] = EMAIL_DESTINATARIO
    mensagem["Subject"] = f"{ASSUNTO_PREFIXO} - {datetime.now():%d/%m/%Y %H:%M}"
    mensagem.set_content(montar_corpo(aprovacoes_portal, produtos_catalogo))
    mensagem.add_attachment(
        ARQUIVO_RELATORIO.read_bytes(),
        maintype="application",
        subtype="vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=ARQUIVO_RELATORIO.name,
    )
    return mensagem


def main(aprovacoes_portal=None, produtos_catalogo=None):
    mensagem = montar_mensagem(aprovacoes_portal, produtos_catalogo)
    with smtplib.SMTP(SMTP_HOST, SMTP_PORTA, timeout=30) as servidor:
        if SMTP_USAR_TLS:  # produção: smtp.gmail.com:587; o servidor de testes não tem TLS
            servidor.starttls(context=ssl.create_default_context())
        if SMTP_USUARIO:
            servidor.login(SMTP_USUARIO, SMTP_SENHA)
        servidor.send_message(mensagem)


if __name__ == "__main__":
    main()