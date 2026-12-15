import re
import unicodedata
from datetime import datetime
from pathlib import Path

import pandas as pd
import pdfplumber
import requests

# ---------------------------------------------------------------- parâmetros
PASTA_FATURAS = Path("dados/faturas")
ARQUIVO_FORNECEDORES = Path("dados/fornecedores.xlsx")
ARQUIVO_SAIDA = Path("robo/saida/relatorio_faturas.xlsx")
URL_COTACAO = "https://economia.awesomeapi.com.br/json/last/USD-BRL,EUR-BRL"
MOEDAS_ESTRANGEIRAS = ["USD", "EUR"]
CAMPOS_OBRIGATORIOS = [
    "numero", "documento", "emissao", "vencimento", "valor_original", "email_contato",
]

COLUNAS_FATURAS = [
    "arquivo", "numero", "documento", "razao_social", "categoria", "emissao",
    "vencimento", "moeda", "valor_original", "cotacao", "valor_brl", "email_contato",
]
COLUNAS_PENDENCIAS = ["arquivo", "motivo"]
COLUNAS_RESUMO = ["razao_social", "qtd_faturas", "total_brl"]
COLUNAS_ANOMALIAS = ["arquivo", "tipo", "detalhe"]

# ------------------------------------------------------------ expressões regulares
DATA = r"(\d{2}/\d{2}/\d{4}|\d{4}-\d{2}-\d{2})"
REGEX_NUMERO = re.compile(r"NF-\d{4}-\d{4}")
REGEX_CNPJ = re.compile(r"(?<!\d)\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}(?!\d)")
REGEX_NIF = re.compile(r"(?<!\d)\d{9}(?!\d)")
REGEX_DATA = re.compile(DATA)
REGEX_EMISSAO = re.compile(
    r"(?:emiss[ãa]o|issue\s*date|invoice\s*date)[^\d\n]{0,20}" + DATA, re.IGNORECASE
)
REGEX_VENCIMENTO = re.compile(
    r"(?:vencimento|due\s*date)[^\d\n]{0,20}" + DATA, re.IGNORECASE
)
REGEX_TOTAL = re.compile(r"\bTotal\b[^\d\n]{0,30}?(\d[\d.,]*)", re.IGNORECASE)
REGEX_REAIS = re.compile(r"R\$\s*(\d[\d.,]*)")
REGEX_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
REGEX_EMAIL_ROTULO = re.compile(
    r"(?:e-?mail|contato|contact)[^@\n]{0,25}?([\w.+-]+@[\w-]+(?:\.[\w-]+)+)", re.IGNORECASE
)


# ------------------------------------------------------------------ utilitários
def so_digitos(texto):
    return re.sub(r"\D", "", texto)


def chave_documento(texto):
    """Chave de cruzamento: 14 dígitos (CNPJ) ou 9 dígitos (NIF)."""
    d = so_digitos(str(texto))
    return d.zfill(14) if len(d) > 9 else d.zfill(9)


def formatar_documento(chave):
    if len(chave) == 14:
        return f"{chave[:2]}.{chave[2:5]}.{chave[5:8]}/{chave[8:12]}-{chave[12:]}"
    return chave


def normalizar_data(texto):
    for formato in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(texto, formato)
        except ValueError:
            pass
    return None


def converter_numero(texto):
    """Aceita 1.500,00 / 1500.00 / 1,200.00 / 1500. O último separador é o decimal."""
    texto = texto.strip(".,")
    ultimo_ponto = texto.rfind(".")
    ultima_virgula = texto.rfind(",")
    posicao = max(ultimo_ponto, ultima_virgula)
    if posicao == -1:
        return float(texto)
    casas_depois = len(texto) - posicao - 1
    se_unico_separador = texto.count(".") + texto.count(",") == 1
    if se_unico_separador and casas_depois == 3:  # 1.500 ou 1,500 = milhar
        return float(re.sub(r"[.,]", "", texto))
    inteiro = re.sub(r"[.,]", "", texto[:posicao])
    return float(f"{inteiro}.{texto[posicao + 1:]}")


def sem_acento(texto):
    base = unicodedata.normalize("NFKD", str(texto))
    return "".join(c for c in base if not unicodedata.combining(c)).strip().lower()


# ------------------------------------------------------------------ cadastro
def carregar_fornecedores():
    df = pd.read_excel(ARQUIVO_FORNECEDORES, dtype=str).fillna("")
    df.columns = [sem_acento(c) for c in df.columns]
    col_doc = next(c for c in df.columns if any(k in c for k in ("documento", "cnpj", "nif")))
    col_razao = next(c for c in df.columns if "razao" in c)
    col_categoria = next(c for c in df.columns if "categoria" in c)
    col_moeda = next(c for c in df.columns if "moeda" in c)
    fornecedores = {}
    for _, linha in df.iterrows():
        chave = chave_documento(linha[col_doc])
        fornecedores.setdefault(chave, {
            "razao_social": linha[col_razao].strip(),
            "categoria": linha[col_categoria].strip(),
            "moeda": linha[col_moeda].strip().upper() or "BRL",
        })
    return fornecedores


def buscar_cotacoes():
    """Retorna {'BRL': 1.0, 'USD': bid, 'EUR': bid}; moeda que falhar fica de fora."""
    cotacoes = {"BRL": 1.0}
    try:
        resposta = requests.get(URL_COTACAO, timeout=15)
        resposta.raise_for_status()
        dados = resposta.json()
        for moeda in MOEDAS_ESTRANGEIRAS:
            cotacoes[moeda] = float(dados[f"{moeda}BRL"]["bid"])
    except Exception:
        pass
    return cotacoes


# ------------------------------------------------------------------ extração
def ler_texto_pdf(caminho):
    with pdfplumber.open(caminho) as pdf:
        return "\n".join((pagina.extract_text() or "") for pagina in pdf.pages)


def extrair_data(texto, regex_rotulo, posicao_datas):
    achado = regex_rotulo.search(texto)
    if achado:
        return normalizar_data(achado.group(1))
    datas = REGEX_DATA.findall(texto)  # plano B: ordem de aparição
    if len(datas) > posicao_datas:
        return normalizar_data(datas[posicao_datas])
    return None


def extrair_valor(texto):
    achados = REGEX_TOTAL.findall(texto) or REGEX_REAIS.findall(texto)
    if not achados:
        return None
    try:
        return converter_numero(achados[-1])
    except ValueError:
        return None


def extrair_email(texto):
    achado = REGEX_EMAIL_ROTULO.search(texto)
    if achado:
        return achado.group(1)
    achado = REGEX_EMAIL.search(texto)
    return achado.group(0) if achado else None


def extrair_documentos_candidatos(texto):
    candidatos = [so_digitos(m) for m in REGEX_CNPJ.findall(texto)]
    candidatos += REGEX_NIF.findall(texto)
    return list(dict.fromkeys(candidatos))  # sem repetição, mantém a ordem


def extrair_campos(texto, fornecedores):
    candidatos = extrair_documentos_candidatos(texto)
    # a fatura também pode trazer o CNPJ do comprador: prefere o que está no cadastro
    documento = next((c for c in candidatos if chave_documento(c) in fornecedores), None)
    if documento is None and candidatos:
        documento = candidatos[0]
    numero = REGEX_NUMERO.search(texto)
    return {
        "numero": numero.group(0) if numero else None,
        "documento": chave_documento(documento) if documento else None,
        "emissao": extrair_data(texto, REGEX_EMISSAO, 0),
        "vencimento": extrair_data(texto, REGEX_VENCIMENTO, 1),
        "valor_original": extrair_valor(texto),
        "email_contato": extrair_email(texto),
    }


# ------------------------------------------------------------------ anomalias
def detectar_anomalias(faturas):
    anomalias = []
    arquivos_por_numero = {}
    for f in faturas:
        arquivos_por_numero.setdefault(f["numero"], []).append(f["arquivo"])

    for f in faturas:
        repetidos = arquivos_por_numero[f["numero"]]
        if len(repetidos) > 1:
            anomalias.append({
                "arquivo": f["arquivo"], "tipo": "NUMERO_DUPLICADO",
                "detalhe": f"{f['numero']} aparece em: {', '.join(sorted(repetidos))}",
            })
        if f["_vencimento_dt"] < f["_emissao_dt"]:
            anomalias.append({
                "arquivo": f["arquivo"], "tipo": "VENCIMENTO_ANTES_EMISSAO",
                "detalhe": f"vencimento {f['vencimento']} anterior à emissão {f['emissao']}",
            })
        if f["valor_brl"] > LIMITE_ALCADA:
            anomalias.append({
                "arquivo": f["arquivo"], "tipo": "VALOR_ACIMA_ALCADA",
                "detalhe": f"R$ {f['valor_brl']:.2f} acima do limite de R$ {LIMITE_ALCADA:.2f}",
            })
    return anomalias


# ------------------------------------------------------------------ principal
def main():
    fornecedores = carregar_fornecedores()
    cotacoes = buscar_cotacoes()
    faturas = []
    pendencias = []

    for caminho in sorted(PASTA_FATURAS.glob("*.pdf"), key=lambda p: p.name.lower()):
        arquivo = caminho.name

        try:
            texto = ler_texto_pdf(caminho)
        except Exception:
            pendencias.append({"arquivo": arquivo, "motivo": "ARQUIVO_ILEGIVEL"})
            continue

        campos = extrair_campos(texto, fornecedores)

        campo_ausente = next((c for c in CAMPOS_OBRIGATORIOS if campos[c] is None), None)
        if campo_ausente:
            pendencias.append({"arquivo": arquivo, "motivo": f"CAMPO_AUSENTE:{campo_ausente}"})
            continue

        fornecedor = fornecedores.get(campos["documento"])
        if fornecedor is None:
            pendencias.append({"arquivo": arquivo, "motivo": "FORNECEDOR_NAO_CADASTRADO"})
            continue

        moeda = fornecedor["moeda"]
        cotacao = cotacoes.get(moeda)
        if cotacao is None:  # API fora do ar ou moeda sem cotação
            pendencias.append({"arquivo": arquivo, "motivo": f"COTACAO_INDISPONIVEL:{moeda}"})
            continue

        faturas.append({
            "arquivo": arquivo,
            "numero": campos["numero"],
            "documento": formatar_documento(campos["documento"]),
            "razao_social": fornecedor["razao_social"],
            "categoria": fornecedor["categoria"],
            "emissao": campos["emissao"].strftime("%d/%m/%Y"),
            "vencimento": campos["vencimento"].strftime("%d/%m/%Y"),
            "moeda": moeda,
            "valor_original": campos["valor_original"],
            "cotacao": cotacao,
            "valor_brl": round(campos["valor_original"] * cotacao, 2),
            "email_contato": campos["email_contato"],
            "_emissao_dt": campos["emissao"],
            "_vencimento_dt": campos["vencimento"],
        })

    anomalias = detectar_anomalias(faturas)

    df_faturas = pd.DataFrame(faturas, columns=COLUNAS_FATURAS + ["_emissao_dt", "_vencimento_dt"])
    df_faturas = df_faturas.sort_values(["numero", "arquivo"]).reset_index(drop=True)[COLUNAS_FATURAS]

    df_pendencias = pd.DataFrame(pendencias, columns=COLUNAS_PENDENCIAS).sort_values("arquivo")

    df_resumo = (
        df_faturas.groupby("razao_social", as_index=False)
        .agg(qtd_faturas=("arquivo", "count"), total_brl=("valor_brl", "sum"))
    )
    df_resumo["total_brl"] = df_resumo["total_brl"].round(2)
    df_resumo = df_resumo.sort_values("total_brl", ascending=False)[COLUNAS_RESUMO]

    df_anomalias = pd.DataFrame(anomalias, columns=COLUNAS_ANOMALIAS).sort_values(["arquivo", "tipo"])

    ARQUIVO_SAIDA.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(ARQUIVO_SAIDA, engine="openpyxl") as escritor:
        df_faturas.to_excel(escritor, sheet_name="faturas", index=False)
        df_pendencias.to_excel(escritor, sheet_name="pendencias", index=False)
        df_resumo.to_excel(escritor, sheet_name="resumo_fornecedor", index=False)
        df_anomalias.to_excel(escritor, sheet_name="anomalias", index=False)


if __name__ == "__main__":
    main()