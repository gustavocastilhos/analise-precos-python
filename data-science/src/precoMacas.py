"""Análise dos preços mensais de maçãs em cidades russas."""

import argparse
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO_DADOS = PROJETO / "data" / "apples_ts.csv"
PASTA_SAIDA = PROJETO / "outputs" / "macas"


def carregar_precos(caminho=ARQUIVO_DADOS):
    """Lê a série temporal e interpola valores internos ausentes de Kaliningrad."""
    precos = pd.read_csv(caminho, index_col=0).T
    if precos.empty:
        raise ValueError("A base de preços está vazia.")
    if precos.columns.has_duplicates:
        raise ValueError("Há cidades duplicadas na base de preços.")
    cidades_ausentes = {"Moscow", "Kaliningrad"} - set(precos.columns)
    if cidades_ausentes:
        raise ValueError(f"Cidades obrigatórias ausentes: {', '.join(sorted(cidades_ausentes))}")
    precos.index = pd.to_datetime(precos.index, format="%m.%Y")
    precos.index.name = "Data"
    precos = precos.apply(pd.to_numeric)
    if not precos.index.is_monotonic_increasing or precos.index.has_duplicates:
        raise ValueError("As datas devem estar em ordem crescente e sem duplicatas.")
    meses_esperados = pd.date_range(precos.index[0], precos.index[-1], freq="MS")
    if not precos.index.equals(meses_esperados):
        raise ValueError("A série deve conter todos os meses entre a primeira e a última data.")
    precos["Kaliningrad"] = precos["Kaliningrad"].interpolate(limit_area="inside")
    if precos.isna().any().any():
        raise ValueError("Ainda existem preços ausentes após a interpolação.")
    if not np.isfinite(precos.to_numpy()).all() or (precos <= 0).any().any():
        raise ValueError("Os preços devem ser finitos e positivos.")
    return precos


def comparar_anos(serie, anos):
    """Retorna os preços de cada mês, alinhados por ano civil."""
    comparacao = {}
    for ano in anos:
        valores = serie[serie.index.year == ano].copy()
        valores.index = valores.index.month
        comparacao[ano] = valores
    return pd.DataFrame(comparacao).reindex(range(1, 13))


def calcular_tendencia(serie):
    """Ajusta uma reta aos preços observados, usando meses desde o início."""
    meses = np.arange(len(serie))
    inclinacao, intercepto = np.polyfit(meses, serie.to_numpy(), 1)
    return pd.Series(inclinacao * meses + intercepto, index=serie.index), inclinacao


def formatar_serie(ax, titulo):
    ax.set_title(titulo)
    ax.set_xlabel("Data")
    ax.set_ylabel("Preço (unidade não informada na base)")
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.grid(alpha=0.25)


def gerar_graficos(precos, pasta_saida=PASTA_SAIDA, exibir=True):
    pasta_saida.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, 5))
    comparar_anos(precos["Moscow"], range(2013, 2017)).plot(ax=ax, marker="o")
    ax.set_title("Preço de maçãs em Moscou por mês e ano")
    ax.set_xlabel("Mês")
    ax.set_ylabel("Preço (unidade não informada na base)")
    ax.set_xticks(range(1, 13))
    ax.legend(title="Ano")
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(pasta_saida / "macasPorAno.png", dpi=150)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(precos.index, precos["Kaliningrad"], label="Preço mensal")
    formatar_serie(ax, "Preço de maçãs em Kaliningrad")
    ax.legend()
    fig.tight_layout()
    fig.savefig(pasta_saida / "macasKaliningrad.png", dpi=150)

    tendencia, _ = calcular_tendencia(precos["Moscow"])
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(precos.index, precos["Moscow"], label="Preço mensal")
    ax.plot(precos.index, tendencia, label="Tendência linear")
    formatar_serie(ax, "Preço de maçãs em Moscou e tendência linear")
    ax.legend()
    fig.tight_layout()
    fig.savefig(pasta_saida / "macasMoscow.png", dpi=150)

    fig, ax = plt.subplots(figsize=(10, 5))
    for cidade in precos.columns:
        ax.plot(precos.index, precos[cidade], label=cidade)
    formatar_serie(ax, "Preço de maçãs por cidade")
    ax.legend(title="Cidade")
    fig.tight_layout()
    fig.savefig(pasta_saida / "macasCidades.png", dpi=150)

    if exibir:
        plt.show()
    else:
        plt.close("all")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sem-exibir", action="store_true", help="Salva os gráficos sem abrir janelas.")
    parser.add_argument("--diretorio-saida", type=Path, default=PASTA_SAIDA, help="Diretório dos gráficos.")
    args = parser.parse_args()

    precos = carregar_precos()
    gerar_graficos(precos, args.diretorio_saida, exibir=not args.sem_exibir)
    print(f"Período: {precos.index[0]:%m/%Y} a {precos.index[-1]:%m/%Y}")
    for cidade in precos.columns:
        inicio, fim = precos[cidade].iloc[[0, -1]]
        variacao = (fim / inicio - 1) * 100
        print(f"{cidade}: {inicio:.2f} -> {fim:.2f} ({variacao:+.1f}%)")
    _, inclinacao = calcular_tendencia(precos["Moscow"])
    print(f"Tendência linear em Moscou: {inclinacao:+.2f} unidade(s) por mês.")
    print(f"Gráficos salvos em: {args.diretorio_saida.resolve()}")


if __name__ == "__main__":
    main()
