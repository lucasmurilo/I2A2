
from accounting_agent.agents.schemas import PlanoOperacao


def test_criar_plano_operacao():
    plano = PlanoOperacao(
        objetivo="Registrar pagamento de aluguel",
        operacao="Pagamento de aluguel de novembro",
        etapas=[
            "Identificar a operação",
            "Consultar o plano de contas",
            "Validar as contas",
            "Registrar o lançamento",
        ],
        justificativa="As contas precisam ser identificadas antes do registro."
    )

    assert plano.objetivo
    assert len(plano.etapas) == 4
    assert plano.etapas[0] == "Identificar a operação"


def test_plano_nao_pode_ter_etapas_vazias():
    try:
        PlanoOperacao(
            objetivo="Registrar pagamento",
            operacao="Pagamento de aluguel",
            etapas=[],
            justificativa="Teste"
        )
    except ValueError:
        assert True
    else:
        assert False, "O schema deveria rejeitar um plano sem etapas."
