import pytest

from accounting_agent.agents.planner import gerar_plano


def test_descricao_vazia_deve_gerar_erro():
    with pytest.raises(ValueError):
        gerar_plano("")


def test_descricao_com_apenas_espacos_deve_gerar_erro():
    with pytest.raises(ValueError):
        gerar_plano("   ")