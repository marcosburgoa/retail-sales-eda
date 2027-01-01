import pandas as pd
import pytest

from src.utils import suprimir_grupos_pequenos, verificar_privacidade


def test_suprime_grupo_de_29_e_mantem_30():
    df = pd.DataFrame({"grupo": ["a", "b"], "clientes": [29, 30]})
    resultado = suprimir_grupos_pequenos(df, "clientes")
    assert list(resultado["grupo"]) == ["b"]


def test_coluna_proibida_falha():
    with pytest.raises(AssertionError):
        verificar_privacidade(pd.DataFrame({"nome_cliente": ["x"]}))


def test_dataframe_sem_colunas_proibidas_passa():
    verificar_privacidade(pd.DataFrame({"cliente_anon": ["c1"]}))


def test_termo_proibido_falha(monkeypatch):
    monkeypatch.setenv("TERMOS_PROIBIDOS", "empresa-secreta")
    with pytest.raises(AssertionError):
        verificar_privacidade("relatório da Empresa-Secreta")
    verificar_privacidade("relatório limpo")
