# Análise de dados com Python

Projeto de estudo e portfólio com exercícios de exploração, limpeza e visualização de dados usando Python. A análise principal investiga preços mensais de maçãs em cidades russas; os demais scripts exploram imóveis, mercado, emissões, hospedagem, HTML e SQL.

## Análise principal: preços de maçãs

**Pergunta:** como os preços registrados variaram ao longo do tempo e entre as cidades?

O arquivo local [apples_ts.csv](data-science/data/apples_ts.csv) contém observações mensais de janeiro de 2013 a março de 2020 para Moscou, Kaliningrad, Petersburgo, Krasnodar e Ecaterimburgo. A origem original, a moeda e a unidade de medida não estão identificadas na base disponível neste repositório.

### Método

1. Ler as datas e os preços por cidade.
2. Preencher o preço ausente de maio de 2013 em Kaliningrad pela média dos meses vizinhos.
3. Comparar as cidades e os meses dos anos de 2013 a 2016.
4. Ajustar uma reta de tendência linear aos dados observados de Moscou.

### Resultados observados

- Em Moscou, o preço registrado passou de **79,72 para 110,28** entre o primeiro e o último mês da série: aumento nominal de aproximadamente **38,3%**.
- Em Kaliningrad, passou de **42,67 para 81,53** no mesmo período: aumento nominal de aproximadamente **91,1%**.
- A reta ajustada para Moscou apresenta inclinação positiva de cerca de **0,44 unidade de preço por mês**, apesar das oscilações ao longo da série.

Essas variações comparam apenas os pontos inicial e final. Os preços não foram corrigidos pela inflação; a reta resume o período observado e **não é uma previsão**. Sem a fonte original, não é possível confirmar a moeda ou comparar os valores com outras bases.

### Visualizações

![Preços mensais de maçãs nas cinco cidades](data-science/outputs/macas/macasCidades.png)

![Preços de maçãs em Moscou e reta de tendência](data-science/outputs/macas/macasMoscow.png)

Os gráficos de [comparação anual de Moscou](data-science/outputs/macas/macasPorAno.png) e [evolução de Kaliningrad](data-science/outputs/macas/macasKaliningrad.png) também são gerados pelo script.

## Análise de aluguel de apartamentos

**Pergunta:** como o aluguel anunciado varia entre os bairros com mais apartamentos na base?

A [base de aluguel](https://github.com/alura-cursos/pandas-conhecendo-a-biblioteca/blob/b22f294c1a53e165bbc141521df98a644629a44c/base-de-dados/aluguel.csv) é disponibilizada no material de [Pandas da Alura](https://www.alura.com.br/conteudo/pandas-conhecendo-biblioteca), que a descreve como dados de imóveis do Rio de Janeiro. A análise usa uma versão fixada do arquivo para evitar mudanças inesperadas. A data de coleta e a licença dos dados não estão identificadas na documentação consultada.

São selecionados apartamentos com aluguel informado e positivo. Para comparar bairros, calcula-se a **mediana do aluguel anunciado** dos dez bairros com mais registros; condomínio e IPTU não entram nessa comparação. Valores de condomínio iguais a zero são mantidos, e os não informados continuam vazios.

Na versão fixada, há **19.525 apartamentos** com aluguel válido, dos quais **745** não informam condomínio. O aluguel mediano é de **R$ 2.700**; entre os bairros mais frequentes, a mediana é de **R$ 3.500** na Barra da Tijuca e **R$ 7.000** em Ipanema. Valores são interpretados em reais pelo contexto da base.

Esses dados são uma amostra de anúncios, não uma pesquisa representativa nem uma medição dos preços atuais. As diferenças também podem refletir características dos imóveis e a composição da amostra.

![Aluguel mediano nos bairros com mais anúncios](data-science/outputs/imoveis/imoveis_por_bairro.png)

## Como executar

Os comandos abaixo são para **PowerShell no Windows**. O projeto foi testado com Python 3.13; o Python 3.15 não é compatível com todas as versões de dependências fixadas.

Na raiz do repositório:

```powershell
cd .\data-science
py -3.13 -m venv .venv313
.\.venv313\Scripts\python.exe -m pip install -r requirements.txt
.\.venv313\Scripts\python.exe .\src\precoMacas.py
```

O script mostra os gráficos e salva os quatro arquivos em `data-science\outputs\macas`. Eles são sobrescritos ao executar novamente. Para salvar sem abrir janelas:

```powershell
.\.venv313\Scripts\python.exe .\src\precoMacas.py --sem-exibir
```

Para salvar em outro diretório, acrescente `--diretorio-saida` seguido do caminho desejado.

Para executar a análise de imóveis, ainda na pasta `data-science`:

```powershell
.\.venv313\Scripts\python.exe .\src\dadosImoveis.py
```

Ela baixa a versão fixada da base e salva o gráfico e os CSVs em `outputs\imoveis`. Para usar uma cópia local, passe `--entrada caminho\aluguel.csv`; use `--diretorio-saida caminho` para escolher outra pasta ou `--exibir` para abrir o gráfico.

O CSV completo mantém as colunas de custo do exercício original: `Valor_por_mes` soma aluguel e condomínio; `Valor_por_ano` multiplica esse valor por 12 e soma IPTU uma vez. **Essa última fórmula pressupõe IPTU anual**, o que não foi confirmado na fonte; use-a apenas como exercício, não como estimativa validada. Se os valores necessários estiverem ausentes, o custo correspondente fica vazio.

### Testes

Na pasta `data-science`:

```powershell
.\.venv313\Scripts\python.exe -m unittest discover -s .\tests -v
```

Os testes verificam as regras de tratamento e agregação de imóveis, além das datas, interpolação, tendência e geração de gráficos das maçãs. Não precisam de internet. O GitHub Actions também executa os testes em pushes e pull requests.

## Outros exercícios

Execute os scripts abaixo a partir da pasta `data-science`, usando `.\.venv313\Scripts\python.exe .\src\NOME_DO_SCRIPT.py`.

| Script | Exercício | Entrada e saída |
| --- | --- | --- |
| [dadosMercado.py](data-science/src/dadosMercado.py) | Seleção de dados de mercado e leitura de planilhas | Lê dados da Alura pela internet e exporta CSV e Excel para `outputs` |
| [emissoesGases.py](data-science/src/emissoesGases.py) | Agrupamento e visualização de emissões | Lê a planilha SEEG local e exibe gráficos; a leitura pode demorar |
| [infoMoveis.py](data-science/src/infoMoveis.py) | Normalização e limpeza de dados de hospedagem | Lê o JSON local e imprime uma amostra |
| [htmml.py](data-science/src/htmml.py) | Extração de tabelas HTML | Lê o HTML local e exporta HTML e CSV para `outputs` |
| [bancos.py](data-science/src/bancos.py) | Consultas e alterações com SQLAlchemy e SQLite em memória | Lê dados da Alura pela internet; o banco não persiste |
| [notasEstudantes.py](data-science/src/notasEstudantes.py) | Exercícios básicos de Python | Solicita uma nota no terminal |

As exportações com o mesmo nome em `outputs` são sobrescritas em novas execuções. Os CSVs gerados em `outputs\imoveis` são ignorados pelo Git; o gráfico é versionado para apresentação. Os arquivos originais em `data` não são alterados por esses scripts.

## Estrutura e tecnologias

```text
data-science/
  data/          Bases locais
  src/
    imoveis/     Leitura, análise e visualização de imóveis
    ...          Scripts executáveis e outros exercícios
  outputs/       Gráficos e arquivos gerados
  tests/         Testes das análises
  requirements.txt
```

Principais bibliotecas: Pandas, NumPy, Matplotlib, SQLAlchemy, openpyxl e lxml.

A planilha local de emissões ocupa aproximadamente 78 MB. Por enquanto ela permanece versionada para não quebrar o exercício; uma migração futura para download externo ou Git LFS deve considerar a disponibilidade da fonte e o histórico já existente.
