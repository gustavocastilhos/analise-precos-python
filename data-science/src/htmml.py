import pandas as pd 
from pathlib import Path

projeto = Path(__file__).resolve().parent.parent
saida = projeto / 'outputs'
saida.mkdir(exist_ok=True)

dados_html =  pd.read_html(projeto / 'data' / 'wiki.html')

print(dados_html)


print(len(dados_html))

top_filmes = dados_html[1]

print(top_filmes)


top_filmes.to_html(saida / 'top_filmes.html') #salvando em html

top_filmes.to_csv(saida / 'top_filmes_csv.csv', index=False) #salvando em csv

print(pd.read_csv(saida / 'top_filmes_csv.csv')) #verifando

