import sys
import tempfile
import unittest
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from precoMacas import calcular_tendencia, carregar_precos, comparar_anos, gerar_graficos


class AnaliseMacasTest(unittest.TestCase):
    def test_compara_anos_civis_sem_pular_janeiro(self):
        datas = pd.date_range("2013-01-01", periods=48, freq="MS")
        serie = pd.Series(np.arange(48), index=datas)
        comparacao = comparar_anos(serie, range(2013, 2017))

        self.assertEqual(comparacao.loc[1, 2014], 12)
        self.assertEqual(comparacao.loc[12, 2014], 23)
        self.assertEqual(comparacao.loc[1, 2016], 36)

    def test_interpolacao_e_datas_da_base(self):
        precos = carregar_precos()
        self.assertEqual(precos.index[0], pd.Timestamp("2013-01-01"))
        self.assertEqual(precos.index[-1], pd.Timestamp("2020-03-01"))
        self.assertAlmostEqual(precos.loc["2013-05-01", "Kaliningrad"], (46.75 + 51.59) / 2)

    def test_rejeita_mes_ausente(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "macas.csv"
            caminho.write_text(
                ",1.2013,3.2013\nMoscow,10,12\nKaliningrad,20,22\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "todos os meses"):
                carregar_precos(caminho)

    def test_rejeita_data_duplicada(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "macas.csv"
            caminho.write_text(
                ",1.2013,1.2013\nMoscow,10,12\nKaliningrad,20,22\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                carregar_precos(caminho)

    def test_rejeita_preco_invalido(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "macas.csv"
            caminho.write_text(
                ",1.2013,2.2013\nMoscow,0,12\nKaliningrad,20,22\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "finitos e positivos"):
                carregar_precos(caminho)

    def test_rejeita_cidade_obrigatoria_ausente(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "macas.csv"
            caminho.write_text(",1.2013,2.2013\nMoscow,10,12\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Cidades obrigatórias ausentes"):
                carregar_precos(caminho)

    def test_tendencia_linear(self):
        serie = pd.Series([3.0, 5.0, 7.0, 9.0])
        tendencia, inclinacao = calcular_tendencia(serie)
        np.testing.assert_allclose(tendencia, serie)
        self.assertAlmostEqual(inclinacao, 2.0)

    def test_graficos_sao_salvos_em_diretorio_informado(self):
        with tempfile.TemporaryDirectory() as diretorio:
            gerar_graficos(carregar_precos(), Path(diretorio), exibir=False)
            self.assertEqual(
                {arquivo.name for arquivo in Path(diretorio).iterdir()},
                {"macasPorAno.png", "macasKaliningrad.png", "macasMoscow.png", "macasCidades.png"},
            )


if __name__ == "__main__":
    unittest.main()
