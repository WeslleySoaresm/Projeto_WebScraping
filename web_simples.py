import requests


from bs4 import BeautifulSoup

pagina = requests.get('https://quotes.toscrape.com/')
dados_pagina = BeautifulSoup(pagina.text, 'html.parser')

todas_citacoes = dados_pagina.find_all('div', class_='quote')

for citacao in todas_citacoes:
    texto = citacao.find('span', class_='text').get_text()
    autor = citacao.find('small', class_='author').get_text()
    print(f'Citacao: {texto}\nAutor: {autor}')
    
