nome=input("Nome do cliente: ") 
veget=input("Cliente vegetariano? (sim/nao) ")
dieta=input("Cliente de dieta? (sim/nao) ")

if veget == "sim" and dieta == "sim":
    prato = "Salada"
elif veget == "sim" and dieta == "nao":
    prato = "Frango grelhado"
elif veget == "nao" and dieta == "sim":
    prato = "Macarrão"
else: 
    prato = "Feijoada"

print(f"{'-'*20}\nCliente: {nome}\nSugestão de prato: {prato}\n{'-'*20}")

pag=input("Qual a forma de pagamento? (dinheiro/cartao) ")

if pag=="dinheiro":
    print (f"** {nome} tem 15% de desconto!**\n{'-'*20}")
else:
    print (f"{nome} não obteve desconto!")
