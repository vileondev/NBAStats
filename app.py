"""Relatório web interativo: predição de PTS na NBA com Regressão Linear.

Cada linha do CSV é o desempenho de UMA equipe em UM jogo da temporada regular.

Executar:  python app.py   ->  http://127.0.0.1:5000
Todos os números exibidos na página são calculados aqui, a partir do CSV.
"""
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # renderização sem interface gráfica

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from flask import Flask, render_template
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "stats_times_regular_final.csv"
# A Vercel serve public/** pela CDN; localmente o próprio Flask serve esta pasta.
STATIC_DIR = BASE_DIR / "public" / "static"
PLOTS_DIR = STATIC_DIR / "plots"

TARGET = "PTS"
FEATURES = ["FGA", "FG_PCT", "FG3A", "FTA", "AST", "REB", "TOV"]
HIST_VARS = ["PTS", "FGA", "FG_PCT", "FG3A", "AST", "REB"]
TEST_SIZE = 0.20
RANDOM_STATE = 42

NAMES = {
    "PTS": "Pontos marcados",
    "FGA": "Arremessos de quadra tentados",
    "FG_PCT": "Aproveitamento de quadra",
    "FG3A": "Arremessos de 3 pontos tentados",
    "FTA": "Lances livres tentados",
    "AST": "Assistências",
    "REB": "Rebotes",
    "TOV": "Desperdícios de posse",
}

JUSTIFICATIONS = {
    "FGA": "Volume ofensivo: sem arremessar não se pontua.",
    "FG_PCT": "Eficiência: a fração dos arremessos que vira cesta.",
    "FG3A": "Perfil de jogo: cestas de longa distância valem um ponto a mais.",
    "FTA": "Pontos “de graça” obtidos pela agressividade ao atacar a cesta.",
    "AST": "Criação coletiva de jogadas e qualidade dos arremessos gerados.",
    "REB": "Disputa de posses (inclui segundas chances no ataque).",
    "TOV": "Posses perdidas antes de qualquer finalização.",
}

NAVY, RED, GRAY, INK, GRID = "#1D428A", "#C8102E", "#9AA5B8", "#0F172A", "#E2E8F0"


# --------------------------------------------------------------------------
# Utilidades
# --------------------------------------------------------------------------
def br(value, decimals=2):
    """Formata número no padrão brasileiro (1.234,56)."""
    text = f"{float(value):,.{decimals}f}"
    if float(text.replace(",", "")) == 0:
        text = text.lstrip("-")  # evita "-0,00"
    return text.replace(",", "§").replace(".", ",").replace("§", ".")


def load_data():
    if not CSV_PATH.exists():
        raise SystemExit(f"Base de dados não encontrada: {CSV_PATH}")
    df = pd.read_csv(CSV_PATH)
    required = ["Team_ID", "Game_ID", "GAME_DATE", "MIN", TARGET, *FEATURES]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise SystemExit(f"Colunas ausentes no CSV: {', '.join(missing)}")
    return df


# --------------------------------------------------------------------------
# Modelagem
# --------------------------------------------------------------------------
def fit_model(train, test, features):
    model = LinearRegression().fit(train[features], train[TARGET])
    pred = model.predict(test[features])
    mse = mean_squared_error(test[TARGET], pred)
    return {
        "model": model,
        "features": features,
        "pred": pred,
        "intercept": float(model.intercept_),
        "coefs": {f: float(c) for f, c in zip(features, model.coef_)},
        "r2": float(r2_score(test[TARGET], pred)),
        "r2_train": float(model.score(train[features], train[TARGET])),
        "mae": float(mean_absolute_error(test[TARGET], pred)),
        "mse": float(mse),
        "rmse": float(np.sqrt(mse)),
    }


def residual_diagnostics(test, multiple):
    """Testes sobre os resíduos do conjunto de teste (modelo múltiplo)."""
    residuals = test[TARGET].to_numpy() - multiple["pred"]
    n, k = len(residuals), len(FEATURES)

    # Breusch-Pagan (versão LM): os resíduos² dependem das variáveis?
    aux = LinearRegression().fit(test[FEATURES], residuals**2)
    lm = n * aux.score(test[FEATURES], residuals**2)

    return {
        "residuals": residuals,
        "mean": float(residuals.mean()),
        "std": float(residuals.std(ddof=1)),
        "skew": float(stats.skew(residuals)),
        "kurtosis": float(stats.kurtosis(residuals)),  # excesso (normal = 0)
        "shapiro_p": float(stats.shapiro(residuals).pvalue),
        "bp_p": float(stats.chi2.sf(lm, k)),
        "within_2rmse": float(np.mean(np.abs(residuals) <= 2 * multiple["rmse"]) * 100),
    }


def variance_inflation(train):
    vif = {}
    for feature in FEATURES:
        others = [f for f in FEATURES if f != feature]
        r2 = LinearRegression().fit(train[others], train[feature]).score(train[others], train[feature])
        vif[feature] = float(1 / max(1 - r2, 1e-12))
    return vif


# --------------------------------------------------------------------------
# Gráficos
# --------------------------------------------------------------------------
def setup_style():
    sns.set_theme(style="whitegrid")
    plt.rcParams.update(
        {
            "axes.edgecolor": GRID,
            "grid.color": GRID,
            "grid.linewidth": 0.8,
            "axes.titlesize": 11,
            "axes.titleweight": "bold",
            "axes.titlecolor": INK,
            "axes.labelcolor": INK,
            "text.color": INK,
            "font.size": 10,
        }
    )


def comma_axes(*axes):
    formatter = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
    for ax in axes:
        ax.xaxis.set_major_formatter(formatter)
        ax.yaxis.set_major_formatter(formatter)


def save(fig, name):
    fig.savefig(PLOTS_DIR / name, dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_histograms(df):
    fig, axes = plt.subplots(2, 3, figsize=(13, 7))
    for ax, var in zip(axes.flat, HIST_VARS):
        # Contagens são inteiras: barras de largura 2 evitam picos artificiais.
        bins = {}
        if pd.api.types.is_integer_dtype(df[var]):
            bins = {"bins": np.arange(df[var].min() - 0.5, df[var].max() + 2, 2)}
        sns.histplot(df[var], kde=True, ax=ax, color=NAVY, alpha=0.35, edgecolor="white", **bins)
        ax.set_title(f"{var} · {NAMES[var]}")
        ax.set_xlabel(var)
        ax.set_ylabel("Frequência")
        comma_axes(ax)
    fig.tight_layout()
    save(fig, "01_histogramas.png")


def plot_scatter_eda(df, corr):
    fig, axes = plt.subplots(2, 4, figsize=(15, 7.5), sharey=True)
    for ax, var in zip(axes.flat, FEATURES):
        ax.scatter(df[var], df[TARGET], s=9, alpha=0.35, color=NAVY, linewidths=0)
        ax.set_title(f"{var}  (r = {br(corr[var], 3)})")
        ax.set_xlabel(var)
        comma_axes(ax)
    for ax in axes[:, 0]:
        ax.set_ylabel(TARGET)
    axes.flat[-1].set_visible(False)
    fig.tight_layout()
    save(fig, "02_scatter_eda.png")


def plot_correlation(df):
    matrix = df[[TARGET, *FEATURES]].corr()
    cmap = LinearSegmentedColormap.from_list("nba", [RED, "#F1F2F4", NAVY])
    labels = matrix.apply(lambda col: col.map(lambda v: br(v, 2)))
    fig, ax = plt.subplots(figsize=(8.5, 7))
    sns.heatmap(
        matrix, annot=labels, fmt="", cmap=cmap, vmin=-1, vmax=1, square=True,
        linewidths=2, linecolor="white", cbar_kws={"label": "r de Pearson", "shrink": 0.8}, ax=ax,
    )
    ax.set_title("Matriz de correlação de Pearson")
    colorbar = ax.collections[0].colorbar
    colorbar.ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: br(v, 2)))
    save(fig, "03_matriz_correlacao.png")


def plot_simple_regression(train, test, simple):
    var = simple["features"][0]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(train[var], train[TARGET], s=12, alpha=0.4, color=GRAY, linewidths=0, label="Treino")
    ax.scatter(test[var], test[TARGET], s=14, alpha=0.7, color=NAVY, linewidths=0, label="Teste")
    xs = np.linspace(min(train[var].min(), test[var].min()), max(train[var].max(), test[var].max()), 100)
    ys = simple["intercept"] + simple["coefs"][var] * xs
    ax.plot(xs, ys, color=RED, linewidth=2.5, label="Reta ajustada")
    ax.set_title(f"Regressão Linear Simples: {TARGET} em função de {var}")
    ax.set_xlabel(f"{var} · {NAMES[var]}")
    ax.set_ylabel(TARGET)
    ax.legend(frameon=False)
    comma_axes(ax)
    save(fig, "04_regressao_simples.png")


def plot_real_vs_predicted(test, multiple):
    y, pred = test[TARGET], multiple["pred"]
    low, high = min(y.min(), pred.min()), max(y.max(), pred.max())
    pad = (high - low) * 0.03
    fig, ax = plt.subplots(figsize=(8, 7))
    ax.scatter(y, pred, s=16, alpha=0.6, color=NAVY, linewidths=0, label="Equipe em um jogo (teste)")
    ax.plot([low - pad, high + pad], [low - pad, high + pad], color=RED, linewidth=2, label="Identidade (y = x)")
    ax.set_xlim(low - pad, high + pad)
    ax.set_ylim(low - pad, high + pad)
    ax.set_aspect("equal")
    ax.set_title(f"Reais vs. previstos · modelo múltiplo (R² = {br(multiple['r2'], 4)})")
    ax.set_xlabel("PTS real")
    ax.set_ylabel("PTS previsto")
    ax.legend(frameon=False)
    comma_axes(ax)
    save(fig, "05_reais_vs_previstos.png")


def plot_residuals(multiple, diag):
    residuals = diag["residuals"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(13, 5.2))
    left.scatter(multiple["pred"], residuals, s=14, alpha=0.6, color=NAVY, linewidths=0)
    left.axhline(0, color=RED, linewidth=2)
    left.set_title("(a) Resíduos vs. valores previstos")
    left.set_xlabel("PTS previsto")
    left.set_ylabel("Resíduo (real − previsto)")

    sns.histplot(residuals, kde=True, ax=right, color=NAVY, alpha=0.35, edgecolor="white")
    right.axvline(diag["mean"], color=RED, linewidth=2, label=f"Média = {br(diag['mean'], 3)}")
    right.set_title("(b) Distribuição dos resíduos")
    right.set_xlabel("Resíduo")
    right.set_ylabel("Frequência")
    right.legend(frameon=False)
    comma_axes(left, right)
    fig.tight_layout()
    save(fig, "06_analise_residuos.png")


def ensure_plots(df, train, test, simple, multiple, corr, diag):
    """Gera (ou sobrescreve) os seis PNGs; pode ser chamada quantas vezes for."""
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    setup_style()
    plot_histograms(df)
    plot_scatter_eda(df, corr)
    plot_correlation(df)
    plot_simple_regression(train, test, simple)
    plot_real_vs_predicted(test, multiple)
    plot_residuals(multiple, diag)


# --------------------------------------------------------------------------
# Relatório
# --------------------------------------------------------------------------
def build_report():
    df = load_data()
    train, test = train_test_split(df, test_size=TEST_SIZE, random_state=RANDOM_STATE)

    corr = df[FEATURES].corrwith(df[TARGET])
    ranking = [
        {"var": var, "name": NAMES[var], "r": float(corr[var]), "r2": float(corr[var] ** 2)}
        for var in corr.abs().sort_values(ascending=False).index
    ]
    best = ranking[0]["var"]  # preditora da regressão simples

    simple = fit_model(train, test, [best])
    multiple = fit_model(train, test, FEATURES)
    diag = residual_diagnostics(test, multiple)
    if os.environ.get("VERCEL") != "1":
        ensure_plots(df, train, test, simple, multiple, corr, diag)

    dates = pd.to_datetime(df["GAME_DATE"])
    first, last = dates.min(), dates.max()
    start_year = first.year if first.month >= 8 else first.year - 1

    # Cada jogo tem duas linhas; quantas linhas de teste têm o "par" no treino?
    paired_test = int(test["Game_ID"].isin(train["Game_ID"]).sum())

    r_fgm = float(df["FGM"].corr(df[TARGET])) if "FGM" in df else None

    identity_error = None
    if {"FGM", "FG3M", "FTM"} <= set(df.columns):
        rebuilt = 2 * df["FGM"] + df["FG3M"] + df["FTM"]
        identity_error = float((df[TARGET] - rebuilt).abs().max())

    describe = df[[TARGET, *FEATURES]].describe()
    dtypes = [
        {"column": c, "dtype": str(t) if pd.api.types.is_numeric_dtype(t) else "object"}
        for c, t in df.dtypes.items()
    ]
    dtype_counts = pd.Series([d["dtype"] for d in dtypes]).value_counts().to_dict()

    vif = variance_inflation(train)
    fg_pct_is_fraction = df["FG_PCT"].max() <= 1

    effects = []
    for var, coef in multiple["coefs"].items():
        if var == "FG_PCT" and fg_pct_is_fraction:
            step, effect = "+1 ponto percentual", coef / 100
        else:
            step, effect = "+1 unidade", coef
        effects.append(
            {"var": var, "name": NAMES[var], "coef": coef, "step": step, "effect": effect,
             "why": JUSTIFICATIONS[var], "vif": vif[var]}
        )

    return {
        "n_rows": len(df),
        "n_cols": df.shape[1],
        "n_missing": int(df.isna().sum().sum()),
        "n_duplicates": int(df.duplicated().sum()),
        "n_teams": int(df["Team_ID"].nunique()),
        "n_games": int(df["Game_ID"].nunique()),
        "season": f"{start_year}-{(start_year + 1) % 100:02d}",
        "date_first": first.strftime("%d/%m/%Y"),
        "date_last": last.strftime("%d/%m/%Y"),
        "n_overtime": int((df["MIN"] > 240).sum()),
        "paired_test": paired_test,
        "n_train": len(train),
        "n_test": len(test),
        "test_pct": round(TEST_SIZE * 100),
        "random_state": RANDOM_STATE,
        "unit": "pontos por jogo",
        "pts_mean": float(df[TARGET].mean()),
        "pts_std": float(df[TARGET].std()),
        "identity_error": identity_error,
        "r_fgm": r_fgm,
        "features": FEATURES,
        "names": NAMES,
        "describe_columns": list(describe.columns),
        "describe_rows": [(stat, describe.loc[stat].tolist()) for stat in describe.index],
        "dtypes": dtypes,
        "dtype_counts": dtype_counts,
        "ranking": ranking,
        "best": best,
        "simple": simple,
        "multiple": multiple,
        "effects": effects,
        "max_vif": max(vif.items(), key=lambda item: item[1]),
        "diag": diag,
        "normal_ok": diag["shapiro_p"] >= 0.05,
        "nearly_normal": abs(diag["skew"]) < 0.5 and abs(diag["kurtosis"]) < 1,
        "homo_ok": diag["bp_p"] >= 0.05,
        "r2_gain_pp": (multiple["r2"] - simple["r2"]) * 100,
        "mae_drop": (1 - multiple["mae"] / simple["mae"]) * 100,
        "mse_drop": (1 - multiple["mse"] / simple["mse"]) * 100,
        "rmse_drop": (1 - multiple["rmse"] / simple["rmse"]) * 100,
    }


app = Flask(__name__, static_folder=STATIC_DIR, static_url_path="/static")
app.jinja_env.filters["br"] = br
REPORT = build_report()


@app.route("/")
def index():
    return render_template("index.html", **REPORT)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=False)
