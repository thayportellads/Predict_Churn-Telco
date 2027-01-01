# Previsão de churn em telecomunicações

**Quais clientes priorizar em uma campanha de retenção?** Entre 7.043 clientes fictícios da base da IBM, 1.869 cancelaram o serviço (26,54%). Os contratos mensais concentraram 1.655 desses cancelamentos, cerca de 89% do total.

[Explorar o notebook](analise_churn.ipynb) · [Ver métricas completas](reports/modelos.csv) · [Consultar o TCC original](churn_telco_tcc_mba_script.ipynb)

## Onde o churn se concentra?

| Contrato | Clientes | Cancelamentos | Taxa dentro do grupo |
|---|---:|---:|---:|
| Mensal | 3.875 | 1.655 | 42,71% |
| Anual | 1.473 | 166 | 11,27% |
| Bienal | 1.695 | 48 | 2,83% |

A taxa de churn nos contratos mensais foi quase quatro vezes a dos anuais. Essa associação ajuda a escolher um público para um piloto. Os dados não permitem concluir que trocar o contrato evitaria o cancelamento.

[Base IBM Telco Customer Churn no Kaggle](https://www.kaggle.com/datasets/yeanzc/telco-customer-churn-ibm-dataset) · [Dados por contrato](reports/contratos.csv)

## Qual modelo usar?

Resultados da nova análise em 1.409 clientes de teste, dos quais 374 cancelaram. A AUC-ROC mede a capacidade de ordenar clientes por risco. A precisão indica a proporção dos alertas que corresponde a cancelamentos, e o recall mostra a parcela dos cancelamentos identificados.

| Modelo | AUC-ROC na validação | AUC-ROC no teste | Precisão | Recall | Alertas |
|---|---:|---:|---:|---:|---:|
| XGBoost | 0,8635 | 0,8547 | 66,88% | 56,15% | 314 |
| Random Forest | 0,8605 | 0,8522 | 68,46% | 51,07% | 279 |
| Regressão logística | 0,8591 | 0,8487 | 63,88% | 57,22% | 335 |

**Decisão para um piloto.** O XGBoost obteve a maior AUC média na validação. Com limite de 0,50, identificou 210 cancelamentos e gerou 104 falsos positivos no teste. A regressão logística identificou mais quatro cancelamentos, com 21 alertas adicionais. O Random Forest teve a maior precisão. As diferenças de AUC são pequenas e não foram testadas quanto à significância estatística.

Antes de adotar um modelo, compare os três com o mesmo orçamento de contatos em dados de validação. Para medir retenção incremental, sorteie clientes elegíveis entre um grupo que recebe a ação e outro de controle. A previsão de risco por si só não mede o efeito da campanha.

## Como reproduzir

### Google Colab

Baixe [analise_churn.ipynb](analise_churn.ipynb) pelo botão de download do GitHub. No [Colab](https://colab.research.google.com/), faça upload do notebook em uma sessão nova e execute as células em ordem. A primeira célula baixa a versão do código usada nesta análise e instala os pacotes. Se solicitado, reinicie a sessão e execute novamente. O Colab pode exigir login na conta Google. A análise dispensa montagem do Drive, planilhas externas e chaves de API.

### Terminal

Na raiz do repositório baixado, use Python 3.12. A execução foi verificada em Linux x86-64.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python executar.py
```

No Windows PowerShell, ative o ambiente com `.venv\\Scripts\\Activate.ps1`. O comando final lê o [ZIP](Telco_customer_churn.xlsx.zip) sem extraí-lo e atualiza os dois arquivos CSV em [reports](reports/).

## Como a comparação foi feita

1. [Preparação dos dados](src/dados.py) — A planilha tem 33 colunas. O código verifica identificadores e rótulos, converte cobranças em números e seleciona 17 variáveis. O alvo é `Churn Value`. Identificadores, motivos de saída, rótulos equivalentes, CLTV e scores prévios ficam fora dos preditores.
2. [Treino e validação](src/modelos.py) — A divisão estratificada reserva 20% para teste, com semente 42. Em cada rodada de validação, o pipeline aprende a mediana para valores ausentes, a escala numérica e a codificação das categorias apenas na parcela de treino. Há 11 cobranças totais em branco.
3. **Escolha dos parâmetros** — A busca em grade usa cinco partes estratificadas e maximiza a AUC-ROC média. São avaliados C de 0,1 e 1 na regressão logística, profundidades 6 e 12 no Random Forest e 3 e 5 no XGBoost.
4. **Avaliação** — Os modelos ajustados são avaliados no mesmo teste. O CSV registra verdadeiros positivos (VP), falsos positivos (FP), falsos negativos (FN) e verdadeiros negativos (VN). A base é fictícia e a divisão é aleatória. Para uso operacional, ainda seria preciso validar com períodos futuros e confirmar quais dados estavam disponíveis no momento da previsão.

## Relação com o trabalho original

O [notebook do TCC](churn_telco_tcc_mba_script.ipynb) preserva as análises exploratórias, os experimentos com SMOTE e os gráficos originais. Ele contém referências ao Drive da autora. A nova análise mantém a proporção original das classes e usa uma seleção explícita de variáveis. As métricas acima pertencem a essa nova execução.

[Documentação e gráficos originais](docs/estudo_original.md)
