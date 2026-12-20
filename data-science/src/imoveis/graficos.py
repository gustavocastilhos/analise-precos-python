"""Visualizações da análise de aluguel."""

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


def grafico_bairros(resumo, destino, exibir=False):
    """Mostra a mediana de aluguel dos dez bairros com mais anúncios."""
    if resumo.empty:
        raise ValueError("Não há bairros com apartamentos válidos para gerar o gráfico.")
    dados = resumo.head(10).sort_values("Aluguel_mediano")
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(dados.index, dados["Aluguel_mediano"], color="#3478a4")
    ax.set_title("Aluguel mediano nos bairros com mais anúncios")
    ax.set_xlabel("Aluguel anunciado (R$)")
    ax.set_ylabel("Bairro")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda valor, _: f"{valor:,.0f}".replace(",", ".")))
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(destino, dpi=150)
    if exibir:
        plt.show()
    plt.close(fig)
