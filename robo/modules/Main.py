import os
from lote import inicia_script
from faturas import main as leitor_de_faturas
from portal import inicia_selenium
from desktop import py_autogui
from enviar_email import main as envial_email
def main(): 
    while True:
        print('escolha uma opcao')
        print('01-config')
        print('02-ler lotes')
        print('03-faturas')
        print('04-portal')
        print('05-erp')
        print('06-email')
        print('sair')
        escolha = float(input('escolha :'))
        if escolha == 0:
            print("fechando robo")
            break
        if escolha == 2:
            inicia_script()
        if escolha == 3:
            leitor_de_faturas()
        if escolha == 4:
            inicia_selenium()
        if escolha == 5:
            py_autogui()
        if escolha == 6:
            envial_email()
        else:
            print("numero invalido")

if __name__ == "__main__":
    main()

