"""Reproduz o projeto inteiro: executa os notebooks 00 a 04 e gera o painel e a apresentação.

Uso (PowerShell):
    $env:BASE_CSV = "C:/caminho/para/base_segmentacao_treinamento_v2.csv"
    python main.py

Para em qualquer erro. Os notebooks são salvos já executados (com gráficos e resultados).
"""
from __future__ import annotations

import subprocess
import sys

from src import build_dashboard, build_slides
from src.utils import RAIZ, caminho_base

NOTEBOOKS = [
    "00_perfil_da_base",
    "01_tratamento_e_limpeza",
    "02_exploracao",
    "03_analises_aprofundadas",
    "04_insights_e_recomendacoes",
]


def executar_notebook(nome: str) -> None:
    arquivo = RAIZ / "notebooks" / f"{nome}.ipynb"
    print(f"\n>> Executando {arquivo.name} ...", flush=True)
    comando = [
        sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace",
        "--ExecutePreprocessor.timeout=1800", str(arquivo),
    ]
    resultado = subprocess.run(comando, cwd=RAIZ / "notebooks")
    if resultado.returncode != 0:
        sys.exit(f"Falha ao executar {arquivo.name}. Corrija o erro acima e rode de novo.")


def main() -> None:
    print(f"Base: {caminho_base()}")  # falha cedo, com mensagem clara, se a base não existir
    for nome in NOTEBOOKS:
        executar_notebook(nome)
    build_dashboard.gerar()
    build_slides.gerar()
    print("\nPronto. Abra reports/dashboard.html e reports/apresentacao.html no navegador.")


if __name__ == "__main__":
    main()
