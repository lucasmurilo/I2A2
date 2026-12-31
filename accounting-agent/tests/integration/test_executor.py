
from accounting_agent.agents.planner import gerar_plano
from accounting_agent.agents.executor import executar_agente


def test_executor_com_gemini_real():
    descricao = (
        "Paguei o aluguel do escritório referente a novembro "
        "de 2026, no valor de R$ 2.500,00, por transferência bancária."
    )

    # Etapa 1: gerar o planejamento com o Gemini
    plano = gerar_plano(descricao)

    print("\n===== PLANEJAMENTO =====")
    print(plano.model_dump_json(indent=2))

    # Etapa 2: executar o plano usando as ferramentas
    resultado = executar_agente(
        descricao=descricao,
        plano=plano,
        espera=0,
    )

    print("\n===== EVENTOS DA EXECUÇÃO =====")
    for evento in resultado["eventos"]:
        print(evento)

    print("\n===== RESULTADO FINAL =====")
    print(resultado)

    # Etapa 3: validar o resultado
    assert resultado["status"] == "concluido"
    assert resultado["motivo"] == "lancamento_confirmado"

    lancamento = resultado["lancamento"]

    assert lancamento["status"] == "registrado"
    assert lancamento["debito"]["codigo"] == "4.1.2"
    assert lancamento["credito"]["codigo"] == "1.1.2"
    assert lancamento["debito"]["valor"] == "2500.00"
    assert lancamento["credito"]["valor"] == "2500.00"
