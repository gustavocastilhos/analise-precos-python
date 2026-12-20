"""Análise de anúncios de aluguel de apartamentos."""

import argparse
from pathlib import Path

from imoveis.analise import preparar_dados, resumir_bairros, selecionar_apartamentos
from imoveis.dados import FONTE_DADOS, carregar_dados
from imoveis.graficos import grafico_bairros


PASTA_SAIDA = Path(__file__).resolve().parent.parent / "outputs" / "imoveis"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrada", default=FONTE_DADOS, help="CSV local ou URL da base de aluguel.")
    parser.add_argument("--diretorio-saida", type=Path, default=PASTA_SAIDA)
    parser.add_argument("--exibir", action="store_true", help="Exibe o gráfico além de salvá-lo.")
    args = parser.parse_args()

    dados = carregar_dados(args.entrada)
    apartamentos = selecionar_apartamentos(dados)
    resumo = resumir_bairros(apartamentos)
    if resumo.empty:
        raise ValueError("Não há apartamentos válidos com bairro informado.")

    args.diretorio_saida.mkdir(parents=True, exist_ok=True)
    apartamentos.to_csv(args.diretorio_saida / "dados_apartamento.csv", sep=";", index=False)
    preparar_dados(dados).to_csv(args.diretorio_saida / "dados_completos.csv", sep=";", index=False)
    resumo.to_csv(args.diretorio_saida / "resumo_bairros.csv", sep=";")
    grafico_bairros(resumo, args.diretorio_saida / "imoveis_por_bairro.png", args.exibir)

    print(f"Anúncios na base: {len(dados)}")
    print(f"Apartamentos com aluguel válido: {len(apartamentos)}")
    print(f"Apartamentos sem condomínio informado: {apartamentos['Condominio'].isna().sum()}")
    print(f"Aluguel mediano dos apartamentos: R$ {apartamentos['Valor'].median():.2f}")
    print(f"Resultados salvos em: {args.diretorio_saida.resolve()}")


if __name__ == "__main__":
    main()
