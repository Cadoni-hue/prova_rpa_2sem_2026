# Regras Claras
se podem ser usadas ou nao, como no leitor de lotes tem o validador de regra do cnpj
# Dados Estruturados
guardados em JSON, CSV, XLSX, PDF
# Volume
muitos csv, pdfs ou xlsx demoraria muito para terminar na mao 
# Repeticao
muitas repeticoes tanto na hora de enviar no portal ou registrar no erp
# AS-IS
o analista recebe os csv e os pdf
abre os lotes
corrige manualmente
abre o cadastro
pega o cnpj
valida ele
faz as comparacoes 
digita manualmente os erps
envia a aprovacao
monta um resumo da execucao e envia por email
# TO-BE
carrega a configuracao
le os lotes
aplica as regras de negocio
le os pdf
consulta a api
gera o relatorio
envia o email
trata os auditorio algum humano
# regras de negocio
normaliza os valores
indentifica o fornecedor
classifica o pagamento
converte a moeda
trata os erros do erp
# limites
Limite da Alcada o valor maximo que pode processar sem a aprovacao humana
# Riscos
mudanca repentina de leiaute
vazamento de credencial
