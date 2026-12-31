from accounting_agent.agents.planner import gerar_plano
from accounting_agent.agents.schemas import PlanoOperacao


def test_gerar_plano_pagamento_aluguel():
    descricao = (
        "Paguei o aluguel do escritório referente a novembro de 2026, "
        "no valor de R$ 2.500,00, por transferência bancária."
    )

    plano = gerar_plano(descricao)

    assert isinstance(plano, PlanoOperacao)
    assert plano.objetivo
    assert plano.operacao
    assert len(plano.etapas) >= 1
    assert plano.justificativa

    print("\nPLANO GERADO PELO ACCOUNTINGAGENT:")
    print(plano.model_dump_json(indent=2))