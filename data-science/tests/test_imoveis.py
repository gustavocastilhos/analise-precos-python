import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

PROJETO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJETO / "src"))

from imoveis.analise import preparar_dados, resumir_bairros, selecionar_apartamentos
from imoveis.dados import carregar_dados


def exemplo_dados():
    return pd.DataFrame([
        ["Apartamento", "Centro", 1, 0, 0, 40, 1000, 0, 100],
        ["Apartamento", "Centro", 2, 1, 1, 70, 2000, None, None],
        ["Apartamento", "Centro", 1, 0, 0, 40, None, 100, 20],
        ["Apartamento", "Norte", 2, 1, 1, 70, 3000, 200, 200],
        ["Casa", "Norte", 2, 1, 1, 80, 2500, None, None],
    ], columns=["Tipo", "Bairro", "Quartos", "Vagas", "Suites", "Area", "Valor", "Condominio", "IPTU"])


class AnaliseImoveisTest(unittest.TestCase):
    def test_selecao_preserva_condominio_zero_ou_ausente(self):
        selecionados = selecionar_apartamentos(exemplo_dados())
        self.assertEqual(len(selecionados), 3)
        self.assertEqual(selecionados.iloc[0]["Condominio"], 0)
        self.assertTrue(pd.isna(selecionados.iloc[1]["Condominio"]))
        self.assertNotIn("Tipo", selecionados.columns)

    def test_custos_nao_tratam_valores_ausentes_como_zero(self):
        dados = preparar_dados(exemplo_dados())
        self.assertEqual(dados.loc[0, "Valor_por_mes"], 1000)
        self.assertEqual(dados.loc[0, "Valor_por_ano"], 12100)
        self.assertTrue(pd.isna(dados.loc[1, "Valor_por_mes"]))
        self.assertTrue(pd.isna(dados.loc[1, "Valor_por_ano"]))

    def test_resumo_agrega_quantidade_e_mediana(self):
        resumo = resumir_bairros(selecionar_apartamentos(exemplo_dados()))
        self.assertEqual(resumo.loc["Centro", "Quantidade"], 2)
        self.assertEqual(resumo.loc["Centro", "Aluguel_mediano"], 1500)

    def test_falha_quando_colunas_obrigatorias_faltam(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "incompleto.csv"
            pd.DataFrame({"Tipo": ["Apartamento"]}).to_csv(caminho, sep=";", index=False)
            with self.assertRaisesRegex(ValueError, "Colunas obrigatórias ausentes"):
                carregar_dados(caminho)

    def test_execucao_com_csv_local_sem_internet(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "entrada.csv"
            saida = Path(diretorio) / "resultado"
            exemplo_dados().to_csv(caminho, sep=";", index=False)
            resultado = subprocess.run(
                [
                    sys.executable, str(PROJETO / "src" / "dadosImoveis.py"),
                    "--entrada", str(caminho), "--diretorio-saida", str(saida),
                ],
                cwd=diretorio,
                env={**os.environ, "MPLBACKEND": "Agg", "PYTHONIOENCODING": "utf-8"},
                capture_output=True, text=True, encoding="utf-8", check=True,
            )
            self.assertIn("Apartamentos com aluguel válido: 3", resultado.stdout)
            self.assertEqual(
                {arquivo.name for arquivo in saida.iterdir()},
                {"dados_apartamento.csv", "dados_completos.csv", "resumo_bairros.csv", "imoveis_por_bairro.png"},
            )
            apartamentos = pd.read_csv(saida / "dados_apartamento.csv", sep=";")
            self.assertEqual(len(apartamentos), 3)
            self.assertEqual(apartamentos["Condominio"].isna().sum(), 1)


if __name__ == "__main__":
    unittest.main()
