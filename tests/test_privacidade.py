"""Garante que nada publicável contém dados individuais, nome de cliente ou o nome da empresa.

Para incluir o nome da empresa na checagem, sem escrevê-lo no repositório, defina antes:
    $env:TERMOS_PROIBIDOS = "termo1,termo2"
"""
import json
import re

import pytest

from src.utils import RAIZ, _termos_proibidos

ARQUIVOS_TEXTO = (
    list((RAIZ / "reports").rglob("*.html"))
    + list((RAIZ / "reports").rglob("*.json"))
    + list((RAIZ / "docs").rglob("*.md"))
    + list((RAIZ / "notebooks").glob("*.ipynb"))
    + [RAIZ / "README.md"]
)
ARQUIVOS_TEXTO = [a for a in ARQUIVOS_TEXTO if a.exists()]


def test_ha_arquivos_para_verificar():
    assert ARQUIVOS_TEXTO, "Nenhum arquivo encontrado para verificar"


@pytest.mark.parametrize("arquivo", ARQUIVOS_TEXTO, ids=lambda a: str(a.relative_to(RAIZ)))
def test_sem_termos_proibidos(arquivo):
    termos = _termos_proibidos()
    if not termos:
        pytest.skip("TERMOS_PROIBIDOS não definido")
    texto = arquivo.read_text(encoding="utf-8", errors="ignore").lower()
    for t in termos:
        assert t not in texto, f"Termo proibido em {arquivo.name}"


@pytest.mark.parametrize("arquivo", ARQUIVOS_TEXTO, ids=lambda a: str(a.relative_to(RAIZ)))
def test_sem_identificadores_de_cliente(arquivo):
    texto = arquivo.read_text(encoding="utf-8", errors="ignore")
    # a coluna de nome só pode aparecer em texto explicativo; nunca como cabeçalho/valor de dados
    if arquivo.suffix == ".json":
        assert "nome_cliente" not in texto
    # cliente_anon (C000001...) só pode aparecer em notebooks com contagens, nunca listado em JSON/HTML publicados
    if arquivo.suffix in {".json", ".html"}:
        assert not re.search(r"\bC\d{6}\b", texto), "Identificador anônimo de cliente encontrado"


def test_cubo_sem_grupos_pequenos():
    cubo = json.loads((RAIZ / "reports" / "data" / "cubo.json").read_text(encoding="utf-8"))
    minimo = cubo["minimo_clientes"]
    assert minimo >= 30
    for nome in ("cubo_a", "cubo_m"):
        tabela = cubo[nome]
        n_linhas = len(tabela["t"])
        assert all(len(v) == n_linhas for v in tabela.values())
        # células pequenas só existem dentro da linha agrupada (g = 1), nunca com dimensões detalhadas
        assert "clientes" not in tabela, "O cubo não deve guardar contagem de clientes por célula pequena"


def test_dados_nao_versionados():
    gitignore = (RAIZ / ".gitignore").read_text(encoding="utf-8")
    for padrao in ("data/", "*.csv", "*.parquet"):
        assert padrao in gitignore
