
from accounting_agent.tools.langchain_tools import (
    FERRAMENTAS,
    consultar_plano_de_contas_tool,
    registrar_lancamento_tool,
)


def test_ferramentas_estao_registradas():
    assert "consultar_plano_de_contas" in FERRAMENTAS
    assert "registrar_lancamento" in FERRAMENTAS


def test_consultar_plano_de_contas():
    resultado = consultar_plano_de_contas_tool.invoke(
        {"termo": "aluguel"}
    )

    assert "4.1.2" in resultado
    assert "Despesa com aluguel" in resultado


def test_registrar_lancamento():
    resultado = registrar_lancamento_tool.invoke({
        "conta_debito": "4.1.2",
        "conta_credito": "1.1.2",
        "valor": "2500.00",
        "historico": "Pagamento do aluguel de novembro de 2026",
    })

    assert '"status": "registrado"' in resultado
    assert '"partidas_dobradas": true' in resultado
