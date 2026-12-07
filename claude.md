# CLAUDE.md — Projeto 1 (1ª VA): Predição de Pontuação (PTS) na NBA com Regressão Linear

## 1. Contexto e Objetivo do Projeto
* **Instituição:** Universidade Federal do Agreste de Pernambuco (UFAPE) — Bacharelado em Ciência da Computação
* **Disciplina:** Introdução à Computação (2026.2) — Prof. Ryan Azevedo
* **Objetivo:** Desenvolver uma aplicação web em **Python + Flask** que atue como o **relatório técnico e interativo** da análise de dados da NBA (`stats_times_regular_final.csv`), implementando modelos de **Regressão Linear Simples** e **Regressão Linear Múltipla** para estimar a variável dependente **`PTS`** (pontos marcados por equipe/temporada) e respondendo a todas as 7 etapas do enunciado.

---

## 2. Stack Tecnológica Obrigatória
* **Backend & Web Framework:** Python 3.10+, Flask
* **Manipulação de Dados:** Pandas, NumPy
* **Machine Learning & Métricas:** Scikit-learn (`LinearRegression`, `train_test_split`, `r2_score`, `mean_absolute_error`, `mean_squared_error`)
* **Visualização Estática:** Matplotlib, Seaborn (backend `Agg` obrigatório para renderização headless sem interface gráfica)
* **Frontend (Templates):** HTML5 semântico + CSS moderno (layout contínuo tipo dashboard/relatório científico com sidebar fixa de navegação por âncoras `#etapa-1` a `#etapa-7` e suporte a responsividade).

---

## 3. Estrutura de Diretórios Esperada
```text
projeto-nba-regressao/
├── claude.md                     # Este arquivo de diretrizes
├── app.py                        # Servidor Flask, pipeline de ML e geração dos plots
├── requirements.txt              # Dependências do projeto
├── stats_times_regular_final.csv # Base de dados original
├── vercel.json                   # Preset Flask para o deploy
├── public/static/                # Servido em /static (CDN na Vercel)
│   ├── css/
│   │   └── style.css             # Estilização do relatório web contínuo
│   └── plots/                    # Gráficos PNG gerados automaticamente via Matplotlib/Seaborn
│       ├── 01_histogramas.png
│       ├── 02_scatter_eda.png
│       ├── 03_matriz_correlacao.png
│       ├── 04_regressao_simples.png
│       ├── 05_reais_vs_previstos.png
│       └── 06_analise_residuos.png
└── templates/
    └── index.html                # Página única contínua exibindo todas as 7 etapas
```

---

## 4. Conhecimento do Dataset (`stats_times_regular_final.csv`)
* **Dimensões:** `2.238` registros × `28` colunas (histórico de temporadas regulares das franquias da NBA).
* **Integridade:** `0` valores ausentes (`NaN`) e `0` registros duplicados.
* **Tipos de Dados:**
  * Identificadores/Categóricas: `TEAM_ID` (int), `TEAM_NAME` (object), `SEASON` (object).
  * Numéricas de Jogo/Desempenho: `GP`, `W`, `L`, `W_PCT`, `MIN`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `FTM`, `FTA`, `FT_PCT`, `OREB`, `DREB`, `REB`, `AST`, `TOV`, `STL`, `BLK`, `BLKA`, `PF`, `PFD`, `PTS`, `PLUS_MINUS`.
* **Nota Metodológica Importante (Evitar Vazamento / Identidade Contábil):**
  * No basquete, $PTS = 2 \cdot (FGM - FG3M) + 3 \cdot FG3M + FTM$. Incluir simultaneamente `FGM`, `FG3M` e `FTM` transforma a regressão em uma identidade algébrica trivial ($R^2 = 1.0$), sem valor preditivo estatístico real.
  * **Variáveis Preditoras Selecionadas (Features de Desempenho e Volume de Jogo):**
    * **Regressão Linear Simples:** `FGA` (Tentativas de arremessos de quadra) ou `AST` (Assistências) — escolher a variável de desempenho não trivial com maior correlação de Pearson com `PTS` (ex.: `FGA` ou `AST` — calcular dinamicamente e justificar no texto).
    * **Regressão Linear Múltipla (mínimo 3 variáveis):** `['FGA', 'FG_PCT', 'FG3A', 'FTA', 'AST', 'REB', 'TOV']` (volume de arremessos, eficiência de quadra, volume de 3 pontos, volume de lances livres, criação de jogadas, rebotes e desperdícios). Essa seleção captura tanto o ritmo/volume ofensivo quanto a eficiência, sem colinearidade exata com `PTS`.

---

## 5. Requisitos Funcionais por Etapa (Mapeamento Direto no `index.html`)

### Cabeçalho & Visão Geral
* Título do projeto, contexto da NBA, problema investigado (*"É possível estimar a quantidade de pontos marcados (`PTS`) por uma equipe da NBA a partir de suas demais estatísticas de desempenho?"*) e cards de resumo rápido do dataset.

### `#etapa-1` — Conhecimento e Exploração da Base de Dados
* Exibir total de registros (`2.238`), total de variáveis (`28`), tabela/badges com tipos de dados (`int64`, `float64`, `object`), contagem de valores ausentes (`0`) e duplicados (`0`).
* Tabela HTML formatada com as **estatísticas descritivas** (`count`, `mean`, `std`, `min`, `25%`, `50%`, `75%`, `max`) das variáveis selecionadas (`PTS` e features).
* Justificativa clara da seleção das variáveis e do descarte de `FGM`/`FG3M`/`FTM` juntos para evitar identidade matemática.

### `#etapa-2` — Análise Exploratória e Visualização (EDA)
* **Gráfico 1 (`01_histogramas.png`):** Grid de histogramas com curva KDE das principais variáveis (`PTS`, `FGA`, `FG_PCT`, `FG3A`, `AST`, `REB`).
* **Gráfico 2 (`02_scatter_eda.png`):** Gráficos de dispersão (*Scatter Plots*) das principais variáveis explicativas contra `PTS`.
* **Gráfico 3 (`03_matriz_correlacao.png`):** Heatmap da matriz de correlação de Pearson (com anotações numéricas) entre `PTS` e as variáveis selecionadas.
* Ranking dinâmico das variáveis com maior associação com `PTS` e texto interpretativo.

### `#etapa-3` — Implementação da Regressão Linear Simples
* Treinar `LinearRegression()` usando apenas **1 variável independente** ($X_{\text{simples}}$, ex.: `FGA` ou `AST` — usando a mesma divisão treino/teste 80/20 com `random_state=42` para consistência).
* Exibir em destaque:
  * **Equação da reta ajustada:** $\widehat{PTS} = \beta_0 + \beta_1 \cdot X$
  * **Coeficiente angular ($\beta_1$)** e **Intercepto ($\beta_0$)** com valores exatos.
  * **Métricas no conjunto de teste:** $R^2$, MAE, MSE e RMSE.
* **Gráfico 4 (`04_regressao_simples.png`):** Scatter plot dos dados reais com a reta de regressão ajustada plotada em destaque.
* Interpretação prática do coeficiente angular (quanto `PTS` varia a cada +1 unidade da variável independente).

### `#etapa-4` — Implementação da Regressão Linear Múltipla
* Treinar `LinearRegression()` usando as **7 variáveis independentes** selecionadas (`FGA`, `FG_PCT`, `FG3A`, `FTA`, `AST`, `REB`, `TOV`).
* Exibir tabela com cada variável, seu respectivo coeficiente ($\beta_i$) e o intercepto ($\beta_0$), além da equação completa do modelo múltiplo.
* **Tabela Comparativa:** Lado a lado entre **Regressão Linear Simples** vs. **Regressão Linear Múltipla** ($R^2$, MAE, MSE, RMSE) destacando o ganho percentual de explicação da variância e redução de erro.
* Justificativa estatística e esportiva da escolha das variáveis.

### `#etapa-5` — Avaliação do Modelo (Treino 80% / Teste 20%)
* Explicar a divisão `train_test_split(..., test_size=0.20, random_state=42)` (1.790 amostras de treino e 448 de teste).
* Cards detalhados com os valores calculados no conjunto de teste (para ambos os modelos, com foco no modelo múltiplo) + explicação didática de cada métrica:
  * **$R^2$ (Coeficiente de Determinação):** Proporção da variância de `PTS` explicada pelo modelo.
  * **MAE (Erro Absoluto Médio):** Erro médio absoluto na mesma unidade da variável alvo (pontos).
  * **MSE (Erro Quadrático Médio):** Média dos erros ao quadrado (penaliza erros maiores).
  * **RMSE (Raiz do Erro Quadrático Médio):** Desvio padrão típico dos erros de previsão em pontos.

### `#etapa-6` — Visualização dos Resultados
* Galeria consolidada (ou referenciada diretamente) garantindo a exibição explícita dos **5 gráficos obrigatórios** do enunciado:
  1. Histograma das variáveis selecionadas (`01_histogramas.png`)
  2. Matriz de correlação (`03_matriz_correlacao.png`)
  3. Gráfico de dispersão com reta de regressão (`04_regressao_simples.png`)
  4. **Gráfico comparando valores reais vs. valores previstos (`05_reais_vs_previstos.png`)** — scatter plot de $y_{\text{teste}}$ vs. $\hat{y}_{\text{teste}}$ com a linha diagonal identidade ($y = x$).
  5. **Gráfico de análise dos resíduos (`06_analise_residuos.png`)** — painel duplo contendo (a) Resíduos vs. Valores Previstos (verificação de homocedasticidade) e (b) Histograma/KDE dos Resíduos (verificação de normalidade com média $\approx 0$).

### `#etapa-7` — Discussão e Interpretação (Perguntas Norteadoras)
Responder de forma clara, objetiva e embasada nos números calculados às **7 perguntas obrigatórias** do PDF:
1. **Qual variável apresentou maior associação com a pontuação?** (Citar correlação de Pearson obtida na Etapa 2).
2. **A Regressão Linear Simples apresentou bons resultados?** (Analisar o $R^2$ e o RMSE de uma única variável, explicando que ela captura a tendência geral, mas deixa variância relevante de fora).
3. **A Regressão Linear Múltipla apresentou resultados melhores?** (Comparar o salto no $R^2$ e a queda acentuada no MAE/RMSE ao combinar volume de arremessos e eficiência).
4. **O que representa o valor de $R^2$ encontrado?** (Interpretar percentualmente a variabilidade total de `PTS` explicada pelas variáveis independentes).
5. **Qual foi o erro médio das estimativas?** (Citar explicitamente os valores de MAE e RMSE em pontos por temporada/jogo).
6. **O modelo apresentou limitações? Quais?** (Multicolinearidade entre estatísticas de basquete, ausência de fatores contextuais como ritmo de jogo/`PACE`, lesões, força dos adversários, evolução histórica da linha de 3 pontos entre temporadas e linearidade estrita).
7. **A Regressão Linear foi adequada para o problema investigado?** (Concluir positivamente com base na forte relação linear aditiva entre volume/eficiência ofensiva e pontos totais, respaldada pela distribuição normal e homocedástica dos resíduos).

---

## 6. Diretrizes de Código e Design (`app.py`, `index.html`, `style.css`)
* **Geração Automática e Idempotente de Gráficos:** Ao iniciar `app.py` (ou via função `ensure_plots()`), o pipeline executa os cálculos, salva todos os `.png` em `public/static/plots/` com `dpi=150` e `bbox_inches='tight'`, e injeta os dicionários de métricas, tabelas e equações diretamente no `render_template('index.html', ...)`. Nenhuma métrica deve ser *hardcoded* no HTML — tudo deve vir do processamento real do Pandas/Scikit-learn.
* **Identidade Visual:** Paleta inspirada em análise esportiva moderna (fundo claro limpo `#F8FAFC`, cards brancos `#FFFFFF` com bordas sutis `#E2E8F0`, azul marinho NBA `#1D428A` e destaque vermelho/laranja quadra `#C8102E`), tipografia legível (`Inter` / `JetBrains Mono` para equações e métricas).
* **Navegação Contínua:** Barra lateral fixa à esquerda com links âncora (`#etapa-1` a `#etapa-7`) destacando a seção ativa durante a rolagem (*scrollspy* leve em JS vanilla) e botão de impressão/exportação PDF (`window.print()`) bem formatado via `@media print`.