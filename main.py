import requests
from bs4 import BeautifulSoup
import pandas as pd
from sqlalchemy import create_engine, text

# Criar banco SQLite em memória
engine = create_engine("sqlite:///:memory:")

# Listas para armazenar dados
citacoes_data = []
metadados_data = []
erros_data = []

# Lista de páginas para scraping (pode expandir)
urls = ["https://quotes.toscrape.com/"]

for url in urls:
    try:
        pagina = requests.get(url, timeout=10)
        pagina.raise_for_status()  # dispara erro se status != 200
        dados_pagina = BeautifulSoup(pagina.text, "html.parser")

        todas_citacoes = dados_pagina.find_all("div", class_="quote")

        for citacao in todas_citacoes:
            texto = citacao.find("span", class_="text").get_text()
            autor = citacao.find("small", class_="author").get_text()

            citacoes_data.append({"texto": texto, "autor": autor, "url": url})

        # Metadados da página
        metadados_data.append({
            "url": url,
            "status_code": pagina.status_code,
            "qtd_citacoes": len(todas_citacoes)
        })

    except Exception as e:
        erros_data.append({"url": url, "erro": str(e)})

# Criar DataFrames
df_citacoes = pd.DataFrame(citacoes_data)
df_metadados = pd.DataFrame(metadados_data)
df_erros = pd.DataFrame(erros_data, columns=["url", "erro"])

# Gravar em tabelas SQL
df_citacoes.to_sql("citacoes", engine, index=False, if_exists="replace")
df_metadados.to_sql("metadados", engine, index=False, if_exists="replace")

if not df_erros.empty:
    df_erros.to_sql("erros", engine, index=False, if_exists="replace")

# Consulta com INNER JOIN: citações + metadados
sql = text("""
    SELECT c.texto, c.autor, m.qtd_citacoes, m.status_code
    FROM citacoes c
    INNER JOIN metadados m ON c.url = m.url
""")

with engine.connect() as conn:
    result = conn.execute(sql)
    df_relatorio = pd.DataFrame(result.fetchall(), columns=result.keys())

# Relatório final
print("=== Relatório Final ===")
print(df_relatorio.head())

print("\n=== Erros registrados ===")
print(df_erros)