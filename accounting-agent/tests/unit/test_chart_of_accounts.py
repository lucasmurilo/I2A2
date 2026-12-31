
from accounting_agent.tools.chart_of_accounts import consultar_plano_de_contas


def test_consultar_conta_aluguel():
    resultado = consultar_plano_de_contas("aluguel")

    assert len(resultado) == 1
    assert resultado[0]["code"] == "4.1.2"
    assert resultado[0]["description"] == "Despesa com aluguel"
    assert resultado[0]["nature"] == "Despesa"


def test_consultar_conta_inexistente():
    resultado = consultar_plano_de_contas("conta inexistente")

    assert resultado == []


def test_consultar_termo_vazio():
    try:
        consultar_plano_de_contas("")
        assert False, "Deveria lançar ValueError"
    except ValueError:
        pass
