import os
import os
from pathlib import Path

# ---------------------------------------------------------------- API (cotação e ERP)
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")
TIMEOUT_HTTP = float(os.getenv("TIMEOUT_HTTP", "10"))

ERP_TOKEN = os.getenv("ERP_TOKEN", "")
ERP_ESQUEMA_AUTH = os.getenv("ERP_ESQUEMA_AUTH", "Bearer")  # "" envia o token puro
ERP_MAX_TENTATIVAS = int(os.getenv("ERP_MAX_TENTATIVAS", "5"))
ERP_ESPERA_INICIAL = float(os.getenv("ERP_ESPERA_INICIAL", "1"))  # segundos
ERP_FATOR_ESPERA = float(os.getenv("ERP_FATOR_ESPERA", "2"))
ERP_ESPERA_MAXIMA = float(os.getenv("ERP_ESPERA_MAXIMA", "30"))

# ---------------------------------------------------------------- e-mail (SMTP)
SMTP_HOST = os.getenv("SMTP_HOST", "localhost")
SMTP_PORTA = int(os.getenv("SMTP_PORTA", "1025"))
SMTP_USAR_TLS = os.getenv("SMTP_USAR_TLS", "false").lower() in ("1", "true", "sim")
SMTP_USUARIO = os.getenv("SMTP_USUARIO", "")
SMTP_SENHA = os.getenv("SMTP_SENHA", "")
EMAIL_REMETENTE = os.getenv("EMAIL_REMETENTE", "robo@contafacil.local")
EMAIL_DESTINATARIO = os.getenv("EMAIL_DESTINATARIO", "financeiro@contafacil.local")
ASSUNTO_PREFIXO = "[RPA ContaFacil] Resumo da execucao"

# ---------------------------------------------------------------- arquivos
PASTA_SAIDA = Path("robo/saida")
ARQUIVO_LOTE_RESULTADO = PASTA_SAIDA / "lote_resultado.csv"
ARQUIVO_RELATORIO = PASTA_SAIDA / "relatorio_faturas.xlsx"
ARQUIVO_LANCAMENTOS = PASTA_SAIDA / "lancamentos_erp.csv"
LIMITE_ALCADA = 10000.00
USUARIO_PORTAL = "robo/.env.example"
SENHA_PORTAL = "robo/.env.example"