"""Tratamento e resumo dos anúncios de aluguel."""

import pandas as pd


def preparar_dados(dados):
    """Acrescenta custos e descrições sem substituir valores ausentes por zero."""
    resultado = dados.copy()
    resultado["Valor_por_mes"] = resultado["Valor"] + resultado["Condominio"]
    resultado["Valor_por_ano"] = resultado["Valor_por_mes"] * 12 + resultado["IPTU"]
    resultado["Descricao"] = (
        resultado["Tipo"] + " em " + resultado["Bairro"]
        + " com " + resultado["Quartos"].astype(str) + " quarto(s) e "
        + resultado["Vagas"].astype(str) + " Vaga(s) de garagem"
    )
    resultado["Possui_Suite"] = pd.Series(pd.NA, index=resultado.index, dtype="string")
    resultado.loc[resultado["Suites"] == 0, "Possui_Suite"] = "Não"
    resultado.loc[resultado["Suites"] > 0, "Possui_Suite"] = "Sim"
    return resultado


def selecionar_apartamentos(dados):
    """Seleciona apartamentos com aluguel informado e positivo."""
    selecionados = dados.loc[
        (dados["Tipo"] == "Apartamento") & (dados["Valor"] > 0)
    ].copy()
    return selecionados.drop(columns="Tipo")


def resumir_bairros(apartamentos):
    """Calcula a quantidade e a mediana de aluguel dos bairros identificados."""
    return (
        apartamentos.dropna(subset=["Bairro"])
        .groupby("Bairro")["Valor"]
        .agg(Quantidade="size", Aluguel_mediano="median")
        .sort_values(["Quantidade", "Bairro"], ascending=[False, True])
    )
