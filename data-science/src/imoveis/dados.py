"""Leitura e validação da base de aluguel."""

import pandas as pd


VERSAO_FONTE = "b22f294c1a53e165bbc141521df98a644629a44c"
FONTE_DADOS = (
    "https://raw.githubusercontent.com/alura-cursos/"
    f"pandas-conhecendo-a-biblioteca/{VERSAO_FONTE}/base-de-dados/aluguel.csv"
)
COLUNAS = (
    "Tipo", "Bairro", "Quartos", "Vagas", "Suites",
    "Area", "Valor", "Condominio", "IPTU",
)


def carregar_dados(origem=FONTE_DADOS):
    """Lê a versão fixada da base ou um CSV local separado por ponto e vírgula."""
    dados = pd.read_csv(origem, sep=";")
    ausentes = set(COLUNAS) - set(dados.columns)
    if ausentes:
        raise ValueError(f"Colunas obrigatórias ausentes: {', '.join(sorted(ausentes))}")
    if dados.empty:
        raise ValueError("A base de imóveis está vazia.")
    for coluna in COLUNAS[2:]:
        dados[coluna] = pd.to_numeric(dados[coluna], errors="raise")
    for coluna in ("Condominio", "IPTU"):
        if (dados[coluna] < 0).any():
            raise ValueError(f"A coluna {coluna} contém valores negativos.")
    return dados
