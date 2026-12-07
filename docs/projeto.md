# PROJETO 1 - 1ª VA

**Instituição:** Ministério da Educação – Universidade Federal do Agreste de Pernambuco (UFAPE)  
**Curso:** Bacharelado em Ciência da Computação  
**Disciplina:** Introdução à Computação  
**Período:** 2026.2  
**Professor:** Ryan Azevedo  

---

## Requisitos Gerais de Desenvolvimento

* O projeto deve ser desenvolvido em **Python**.
* O relatório de análise deve ser apresentado por meio de um **sistema web** desenvolvido em Python (Obrigatório: **Flask**).
* O sistema deve funcionar como o relatório do projeto, exibindo os resultados para cada item do enunciado.

---

## Contextualização

A NBA (*National Basketball Association*) disponibiliza uma grande quantidade de dados estatísticos relacionados ao desempenho de suas equipes. Essas informações permitem investigar relações entre diferentes indicadores de desempenho e desenvolver modelos computacionais capazes de realizar estimativas.

Nesta atividade, o grupo deverá desenvolver um modelo de Aprendizado de Máquina utilizando o algoritmo de **Regressão Linear**, com o objetivo de investigar a relação entre as estatísticas das equipes e construir um modelo capaz de estimar uma variável numérica a partir de outras variáveis disponíveis na base de dados.

---

## Objetivo Geral

Implementar um modelo de Regressão Linear utilizando Python e uma base de dados histórica de equipes da NBA, aplicando conceitos de Ciência de Dados e Aprendizado de Máquina.

---

## Problema Proposto

**É possível estimar a quantidade de pontos marcados por uma equipe da NBA a partir de suas demais estatísticas de desempenho?**

Para responder a essa pergunta, o grupo deverá desenvolver um modelo de Regressão Linear capaz de estimar a variável `PTS` (pontos marcados), utilizando outras variáveis estatísticas disponíveis na base de dados:
* **Variável dependente:** `PTS` (pontos marcados).
* **Variáveis independentes:** demais estatísticas constantes na base.

---

## Desenvolvimento da Atividade

O grupo deverá realizar as seguintes etapas:

### Etapa 1 – Conhecimento e exploração da base de dados
* Carregar a base de dados utilizando **Pandas**.
* Identificar a quantidade de registros e variáveis.
* Identificar os tipos de dados.
* Verificar a existência de valores ausentes e duplicados.
* Apresentar as estatísticas descritivas das variáveis utilizadas.
* Selecionar as variáveis que poderão contribuir para a estimativa da pontuação.

### Etapa 2 – Análise exploratória e visualização
O grupo deverá produzir:
* Histogramas das principais variáveis selecionadas.
* Gráficos de dispersão (*Scatter Plot*).
* Matriz de correlação entre as variáveis.
* Identificação das variáveis que apresentam maior associação com `PTS`.
* Apresentar uma breve interpretação dos resultados encontrados.

### Etapa 3 – Implementação da Regressão Linear Simples
Inicialmente, o grupo deverá implementar uma Regressão Linear Simples, selecionando apenas uma variável independente para estimar a pontuação (`PTS`).

> **Exemplo:**  
> $$\text{PTS} = f(\text{REB})$$

O grupo deverá:
* Construir o modelo.
* Apresentar a equação da reta de regressão.
* Identificar o coeficiente angular e o intercepto.
* Construir o gráfico de dispersão com a reta ajustada.
* Interpretar o resultado obtido.

### Etapa 4 – Implementação da Regressão Linear Múltipla
Após a implementação simples, o grupo deverá desenvolver um modelo de Regressão Linear Múltipla, utilizando **pelo menos três variáveis independentes** para estimar `PTS`.

> **Exemplo:**  
> $$\text{PTS} = f(\text{REB}, \text{AST}, \text{STL}, \text{TOV})$$

* O grupo deverá justificar a escolha das variáveis e comparar os resultados com a Regressão Linear Simples.

### Etapa 5 – Avaliação do modelo
O grupo deverá dividir os dados em treinamento e teste, utilizando uma proporção de **80% para treinamento** e **20% para teste**.

Deverá calcular e apresentar as seguintes métricas:
* **$R^2$** (Coeficiente de Determinação).
* **MAE** (Erro Absoluto Médio).
* **MSE** (Erro Quadrático Médio).
* **RMSE** (Raiz do Erro Quadrático Médio).

* O grupo deverá explicar o significado de cada métrica e interpretar os resultados obtidos.

### Etapa 6 – Visualização dos resultados
O trabalho deverá apresentar obrigatoriamente:
1. Histograma das variáveis selecionadas.
2. Matriz de correlação.
3. Gráfico de dispersão com reta de regressão.
4. Gráfico comparando valores reais e valores previstos.
5. Gráfico de análise dos resíduos.

### Etapa 7 – Discussão e interpretação
O grupo deverá responder às seguintes perguntas:
1. Qual variável apresentou maior associação com a pontuação?
2. A Regressão Linear Simples apresentou bons resultados?
3. A Regressão Linear Múltipla apresentou resultados melhores?
4. O que representa o valor de $R^2$ encontrado?
5. Qual foi o erro médio das estimativas?
6. O modelo apresentou limitações? Quais?
7. A Regressão Linear foi adequada para o problema investigado?

---

## Ferramentas e Tecnologias

A implementação deverá utilizar:
* Python
* Flask
* Pandas
* NumPy
* Matplotlib
* Seaborn
* Scikit-learn

---

## Apresentação

O grupo deverá realizar uma apresentação explicando:
* O funcionamento da Regressão Linear.
* O problema investigado.
* As variáveis utilizadas.
* O processo de desenvolvimento do modelo.
* Os gráficos e resultados obtidos.
* As conclusões da investigação.

> **Nota:** Todos os integrantes deverão participar da apresentação e demonstrar conhecimento sobre a implementação realizada.

---

## Considerações Finais

O objetivo desta atividade não é apenas executar um algoritmo, mas compreender como técnicas de Aprendizado de Máquina podem ser utilizadas para investigar problemas reais. O grupo deverá demonstrar capacidade de interpretar dados, construir modelos, avaliar resultados e apresentar conclusões fundamentadas em evidências estatísticas.
