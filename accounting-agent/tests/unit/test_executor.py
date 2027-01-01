
import json

from langchain_core.messages import AIMessage
from langchain_core.tools import tool

from accounting_agent.agents.executor import (
    executar_agente,
    executar_com_seguranca,
)
from accounting_agent.agents.schemas import PlanoOperacao
from accounting_agent.tools.langchain_tools import (
    FERRAMENTAS,
    ErroTransitorio,
)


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
                    "historico": (
                        "Pagamento do aluguel de novembro de 2026"
                    ),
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


def test_executor_identifica_ferramenta_inexistente():
    chamada = {
        "name": "ferramenta_inexistente",
        "args": {},
        "id": "call_erro_1",
    }

    resultado = executar_com_seguranca(
        chamada=chamada,
        ferramentas=FERRAMENTAS,
        contas_consultadas=set(),
        espera=0,
    )

    assert resultado.status == "error"


def test_executor_identifica_argumentos_invalidos():
    chamada = {
        "name": "consultar_plano_de_contas",
        "args": {},
        "id": "call_erro_2",
    }

    resultado = executar_com_seguranca(
        chamada=chamada,
        ferramentas=FERRAMENTAS,
        contas_consultadas=set(),
        espera=0,
    )

    assert resultado.status == "error"
    assert resultado.tool_call_id == "call_erro_2"


def test_executor_identifica_conta_inexistente_no_plano():
    chamada = {
        "name": "registrar_lancamento",
        "args": {
            "conta_debito": "9.9.9",
            "conta_credito": "1.1.2",
            "valor": "2500.00",
            "historico": "Pagamento do aluguel de novembro de 2026",
        },
        "id": "call_erro_3",
    }

    resultado = executar_com_seguranca(
        chamada=chamada,
        ferramentas=FERRAMENTAS,
        contas_consultadas={"9.9.9", "1.1.2"},
        espera=0,
    )

    assert resultado.status == "error"
    assert resultado.tool_call_id == "call_erro_3"
    assert "conta" in resultado.content.lower()


def test_executor_repete_erro_transitorio_ate_obter_sucesso():
    tentativas = {"quantidade": 0}

    @tool("ferramenta_instavel")
    def ferramenta_instavel(termo: str) -> str:
        """Simula uma ferramenta com falha temporária."""
        tentativas["quantidade"] += 1

        if tentativas["quantidade"] <= 2:
            raise ErroTransitorio("Falha temporária de conexão.")

        return f"Consulta concluída: {termo}"

    chamada = {
        "name": "ferramenta_instavel",
        "args": {"termo": "aluguel"},
        "id": "call_retry_1",
    }

    resultado = executar_com_seguranca(
        chamada=chamada,
        ferramentas={
            ferramenta_instavel.name: ferramenta_instavel
        },
        contas_consultadas=set(),
        max_tentativas=3,
        espera=0,
    )

    assert resultado.status == "success"
    assert tentativas["quantidade"] == 3
    assert "Consulta concluída: aluguel" in resultado.content


def test_executor_interrompe_apos_limite_de_erros_transitorios():
    tentativas = {"quantidade": 0}

    @tool("ferramenta_indisponivel")
    def ferramenta_indisponivel(termo: str) -> str:
        """Simula uma ferramenta permanentemente indisponível."""
        tentativas["quantidade"] += 1

        raise ErroTransitorio("Serviço temporariamente indisponível.")

    chamada = {
        "name": "ferramenta_indisponivel",
        "args": {"termo": "aluguel"},
        "id": "call_retry_2",
    }

    resultado = executar_com_seguranca(
        chamada=chamada,
        ferramentas={
            ferramenta_indisponivel.name: ferramenta_indisponivel
        },
        contas_consultadas=set(),
        max_tentativas=3,
        espera=0,
    )

    assert resultado.status == "error"
    assert tentativas["quantidade"] == 3
    assert resultado.tool_call_id == "call_retry_2"


def test_executor_respeita_limite_de_iteracoes():
    modelo = ModeloSimulado([
        AIMessage(
            content="",
            tool_calls=[{
                "name": "consultar_plano_de_contas",
                "args": {"termo": "aluguel"},
                "id": "call_limite_1",
            }],
        ),
        AIMessage(
            content="",
            tool_calls=[{
                "name": "consultar_plano_de_contas",
                "args": {"termo": "bancos"},
                "id": "call_limite_2",
            }],
        ),
    ])

    resultado = executar_agente(
        descricao="Pagar aluguel de R$ 2.500,00.",
        plano=criar_plano(),
        modelo=modelo,
        max_iteracoes=2,
        espera=0,
    )

    assert resultado["status"] == "interrompido"
    assert resultado["motivo"] == "limite_de_iteracoes"
    assert resultado["voltas"] == 2
    assert resultado["lancamento"] is None
    assert len(resultado["eventos"]) == 2


def test_executor_interrompe_apos_erros_consecutivos():
    modelo = ModeloSimulado([
        AIMessage(
            content="",
            tool_calls=[{
                "name": "ferramenta_inexistente",
                "args": {},
                "id": "call_erro_loop_1",
            }],
        ),
        AIMessage(
            content="",
            tool_calls=[{
                "name": "outra_ferramenta_inexistente",
                "args": {},
                "id": "call_erro_loop_2",
            }],
        ),
    ])

    resultado = executar_agente(
        descricao="Pagar aluguel de R$ 2.500,00.",
        plano=criar_plano(),
        modelo=modelo,
        max_erros=2,
        espera=0,
    )

    assert resultado["status"] == "interrompido"
    assert resultado["motivo"] == "erros_repetidos"
    assert resultado["voltas"] == 2
    assert resultado["lancamento"] is None
    assert len(resultado["eventos"]) == 2

    assert all(
        evento["status"] == "error"
        for evento in resultado["eventos"]
    )


def test_executor_recupera_apos_erro_de_ferramenta():
    modelo = ModeloSimulado([
        AIMessage(
            content="",
            tool_calls=[{
                "name": "ferramenta_inexistente",
                "args": {},
                "id": "call_recuperacao_1",
            }],
        ),
        AIMessage(
            content="",
            tool_calls=[{
                "name": "consultar_plano_de_contas",
                "args": {"termo": "aluguel"},
                "id": "call_recuperacao_2",
            }],
        ),
        AIMessage(
            content="",
            tool_calls=[{
                "name": "consultar_plano_de_contas",
                "args": {"termo": "bancos"},
                "id": "call_recuperacao_3",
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
                    "historico": (
                        "Pagamento do aluguel de novembro de 2026"
                    ),
                },
                "id": "call_recuperacao_4",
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
        max_erros=2,
        espera=0,
    )

    assert resultado["status"] == "concluido"
    assert resultado["motivo"] == "lancamento_confirmado"
    assert resultado["voltas"] == 5

    assert resultado["lancamento"]["status"] == "registrado"
    assert resultado["lancamento"]["debito"]["codigo"] == "4.1.2"
    assert resultado["lancamento"]["credito"]["codigo"] == "1.1.2"

    assert resultado["eventos"][0]["status"] == "error"

    assert all(
        evento["status"] == "success"
        for evento in resultado["eventos"][1:]
    )


# ============================================================
# NOVO TESTE 1: IMPEDIR MÚLTIPLAS FERRAMENTAS NA MESMA ITERAÇÃO
# ============================================================

def test_executor_impede_multiplas_ferramentas_na_mesma_iteracao():
    execucoes = {
        "consulta": 0,
        "registro": 0,
    }

    @tool("consultar_plano_de_contas")
    def consultar(termo: str) -> str:
        """Ferramenta simulada de consulta."""
        execucoes["consulta"] += 1
        return json.dumps([
            {"code": "4.1.2", "description": "Despesa com aluguel"}
        ])

    @tool("registrar_lancamento")
    def registrar(
        conta_debito: str,
        conta_credito: str,
        valor: float,
        historico: str,
    ) -> str:
        """Ferramenta simulada de registro."""
        execucoes["registro"] += 1
        return json.dumps({"status": "registrado"})

    ferramentas_teste = {
        consultar.name: consultar,
        registrar.name: registrar,
    }

    modelo = ModeloSimulado([
        AIMessage(
            content="",
            tool_calls=[
                {
                    "name": "consultar_plano_de_contas",
                    "args": {"termo": "aluguel"},
                    "id": "call_multipla_1",
                },
                {
                    "name": "consultar_plano_de_contas",
                    "args": {"termo": "bancos"},
                    "id": "call_multipla_2",
                },
            ],
        ),
        AIMessage(
            content="Não foi possível executar as chamadas."
        ),
    ])

    resultado = executar_agente(
        descricao="Pagar aluguel de R$ 2.500,00.",
        plano=criar_plano(),
        modelo=modelo,
        ferramentas=ferramentas_teste,
        espera=0,
    )

    # Nenhuma das duas ferramentas pode ser executada.
    assert execucoes["consulta"] == 0
    assert execucoes["registro"] == 0

    assert resultado["status"] == "interrompido"
    assert resultado["motivo"] == "resposta_sem_registro"

    # As duas chamadas rejeitadas devem aparecer no histórico.
    assert len(resultado["eventos"]) == 2

    assert all(
        evento["status"] == "error"
        for evento in resultado["eventos"]
    )

    assert all(
        "múltiplas ferramentas" in evento["resultado"].lower()
        for evento in resultado["eventos"]
    )


# ============================================================
# NOVO TESTE 2: IMPEDIR LANÇAMENTO DUPLICADO
# ============================================================

def test_executor_impede_registro_duplicado():
    execucoes = {"registro": 0}

    @tool("registrar_lancamento")
    def registrar(
        conta_debito: str,
        conta_credito: str,
        valor: float,
        historico: str,
    ) -> str:
        """Simula o registro de um lançamento contábil."""
        execucoes["registro"] += 1

        return json.dumps({
            "status": "registrado",
            "debito": {
                "codigo": conta_debito,
                "descricao": "Despesa com aluguel",
                "valor": str(valor),
            },
            "credito": {
                "codigo": conta_credito,
                "descricao": "Bancos conta movimento",
                "valor": str(valor),
            },
            "historico": historico,
            "validacao": {
                "contas_existentes": True,
                "partidas_dobradas": True,
            },
        })

    ferramentas_teste = {
        "consultar_plano_de_contas": (
            FERRAMENTAS["consultar_plano_de_contas"]
        ),
        "registrar_lancamento": registrar,
    }

    argumentos_registro = {
        "conta_debito": "4.1.2",
        "conta_credito": "1.1.2",
        "valor": "2500.00",
        "historico": "Pagamento do aluguel de novembro de 2026",
    }

    modelo = ModeloSimulado([
        # Iteração 1: consultar aluguel.
        AIMessage(
            content="",
            tool_calls=[{
                "name": "consultar_plano_de_contas",
                "args": {"termo": "aluguel"},
                "id": "call_duplicado_1",
            }],
        ),

        # Iteração 2: consultar bancos.
        AIMessage(
            content="",
            tool_calls=[{
                "name": "consultar_plano_de_contas",
                "args": {"termo": "bancos"},
                "id": "call_duplicado_2",
            }],
        ),

        # Iteração 3: primeiro registro.
        AIMessage(
            content="",
            tool_calls=[{
                "name": "registrar_lancamento",
                "args": argumentos_registro,
                "id": "call_duplicado_3",
            }],
        ),

        # Iteração 4: tentativa de registrar novamente.
        AIMessage(
            content="",
            tool_calls=[{
                "name": "registrar_lancamento",
                "args": argumentos_registro,
                "id": "call_duplicado_4",
            }],
        ),

        # Iteração 5: resposta final.
        AIMessage(
            content="O lançamento foi registrado."
        ),
    ])

    resultado = executar_agente(
        descricao=(
            "Paguei o aluguel do escritório referente a novembro "
            "de 2026, no valor de R$ 2.500,00, por transferência."
        ),
        plano=criar_plano(),
        modelo=modelo,
        ferramentas=ferramentas_teste,
        espera=0,
    )

    # A ferramenta de registro deve ter sido executada somente uma vez.
    assert execucoes["registro"] == 1

    # O primeiro lançamento deve ser preservado.
    assert resultado["status"] == "concluido"
    assert resultado["motivo"] == "lancamento_confirmado"
    assert resultado["lancamento"]["status"] == "registrado"

    assert resultado["lancamento"]["debito"]["codigo"] == "4.1.2"
    assert resultado["lancamento"]["credito"]["codigo"] == "1.1.2"

    # O segundo pedido deve ser rejeitado e registrado no histórico.
    evento_duplicado = resultado["eventos"][-1]

    assert evento_duplicado["ferramenta"] == "registrar_lancamento"
    assert evento_duplicado["status"] == "error"
    assert "já foi confirmado" in evento_duplicado["resultado"]
