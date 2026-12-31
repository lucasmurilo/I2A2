
from langchain_core.messages import AIMessage

from accounting_agent.agents.executor import executar_agente
from accounting_agent.agents.schemas import PlanoOperacao


class ModeloSimulado:
    """Modelo de teste que devolve respostas previamente definidas."""

    def __init__(self, respostas):
        self.respostas = list(respostas)

    def invoke(self, mensagens):
        return self.respostas.pop(0)


def criar_plano():
    return PlanoOperacao(
        objetivo="Registrar o pagamento do aluguel.",
        operacao="Pagamento de aluguel",
        etapas=[
            "Consultar a conta de aluguel.",
            "Consultar a conta bancária.",
            "Registrar o lançamento.",
        ],
        justificativa="Validar as contas antes do registro.",
    )


def test_executor_consulta_contas_e_registra_lancamento():
    modelo = ModeloSimulado([
        AIMessage(
            content="",
            tool_calls=[{
                "name": "consultar_plano_de_contas",
                "args": {"termo": "aluguel"},
                "id": "call_1",
            }],
        ),
        AIMessage(
            content="",
            tool_calls=[{
                "name": "consultar_plano_de_contas",
                "args": {"termo": "bancos"},
                "id": "call_2",
            }],
        ),
        AIMessage(
            content="",
            tool_calls=[{
                "name": "registrar_lancamento",
                "args": {
                    "conta_debito": "4.1.2",
                    "conta_credito": "1.1.2",
                    "valor": "2500.00",
                    "historico": "Pagamento do aluguel de novembro de 2026",
                },
                "id": "call_3",
            }],
        ),
        AIMessage(
            content="Lançamento registrado com sucesso."
        ),
    ])

    resultado = executar_agente(
        descricao=(
            "Paguei o aluguel do escritório referente a novembro "
            "de 2026, no valor de R$ 2.500,00, por transferência."
        ),
        plano=criar_plano(),
        modelo=modelo,
        espera=0,
    )

    assert resultado["status"] == "concluido"
    assert resultado["motivo"] == "lancamento_confirmado"
    assert resultado["lancamento"]["status"] == "registrado"
    assert resultado["lancamento"]["debito"]["codigo"] == "4.1.2"
    assert resultado["lancamento"]["credito"]["codigo"] == "1.1.2"


def test_executor_impede_registro_sem_consultar_contas():
    modelo = ModeloSimulado([
        AIMessage(
            content="",
            tool_calls=[{
                "name": "registrar_lancamento",
                "args": {
                    "conta_debito": "4.1.2",
                    "conta_credito": "1.1.2",
                    "valor": "2500.00",
                    "historico": "Pagamento de aluguel",
                },
                "id": "call_4",
            }],
        ),
        AIMessage(content="Não foi possível registrar."),
    ])

    resultado = executar_agente(
        descricao="Pagar aluguel de R$ 2.500,00.",
        plano=criar_plano(),
        modelo=modelo,
        espera=0,
    )

    assert resultado["status"] == "interrompido"
    assert resultado["motivo"] == "resposta_sem_registro"
    assert resultado["lancamento"] is None
    assert "ainda não foram consultadas" in (
        resultado["eventos"][0]["resultado"]
    )
