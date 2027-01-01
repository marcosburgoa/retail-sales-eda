"""Utilitários compartilhados do projeto retail-sales-eda.

Só entra aqui o que é reaproveitado fora dos notebooks:
regra de privacidade (grupos pequenos), tema dos gráficos e verificação de privacidade.
"""
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

RAIZ = Path(__file__).resolve().parents[1]
MINIMO_CLIENTES = 30
NOME_ARQUIVO_BASE = "base_segmentacao_treinamento_v2.csv"

# Paleta acessível (distinguível por quem tem daltonismo; Okabe-Ito adaptada)
PALETA = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9", "#F0E442", "#555555"]

COLUNAS_PROIBIDAS = {"nome_cliente", "id_cliente"}


def caminho_base() -> Path:
    """Caminho do CSV bruto. Usa a variável BASE_CSV; senão, data/raw/."""
    valor = os.environ.get("BASE_CSV")
    caminho = Path(valor) if valor else RAIZ / "data" / "raw" / NOME_ARQUIVO_BASE
    if not caminho.exists():
        raise FileNotFoundError(
            f"Base não encontrada em {caminho}. Defina a variável BASE_CSV ou "
            f"coloque o arquivo em data/raw/{NOME_ARQUIVO_BASE}."
        )
    return caminho


def suprimir_grupos_pequenos(df: pd.DataFrame, coluna_clientes: str, minimo: int = MINIMO_CLIENTES) -> pd.DataFrame:
    """Remove linhas agregadas de grupos com menos de `minimo` clientes (privacidade)."""
    return df[df[coluna_clientes] >= minimo].copy()


def aplicar_tema() -> None:
    """Tema padrão dos gráficos: fundo branco, fonte legível, paleta acessível."""
    pio.templates["varejo"] = go.layout.Template(
        layout=go.Layout(
            font=dict(family="Segoe UI, Arial, sans-serif", size=14, color="#222222"),
            colorway=PALETA,
            paper_bgcolor="white",
            plot_bgcolor="white",
            title=dict(font=dict(size=18)),
            xaxis=dict(showgrid=False, linecolor="#999999"),
            yaxis=dict(gridcolor="#E6E6E6", linecolor="#999999"),
            margin=dict(l=60, r=30, t=70, b=50),
            legend=dict(orientation="h", yanchor="bottom", y=-0.25),
        )
    )
    pio.templates.default = "varejo"


def _termos_proibidos() -> list[str]:
    bruto = os.environ.get("TERMOS_PROIBIDOS", "")
    return [t.strip().lower() for t in bruto.split(",") if t.strip()]


def verificar_privacidade(objeto) -> None:
    """Falha se encontrar colunas proibidas ou termos proibidos.

    Aceita DataFrame (checa colunas) ou texto (checa termos em TERMOS_PROIBIDOS, separados por vírgula).
    """
    if isinstance(objeto, pd.DataFrame):
        achadas = COLUNAS_PROIBIDAS.intersection(objeto.columns)
        if achadas:
            raise AssertionError(f"Colunas proibidas presentes: {sorted(achadas)}")
        return
    texto = str(objeto).lower()
    for termo in _termos_proibidos():
        if termo in texto:
            raise AssertionError("Termo proibido encontrado no conteúdo (ver TERMOS_PROIBIDOS).")
