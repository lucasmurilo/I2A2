
from accounting_agent.agents.planner import gerar_plano
from accounting_agent.agents.executor import executar_agente


def formatar_resultado_execucao(resultado):
    """
    Gera um relatório organizado com o resumo contábil
    e o histórico técnico da execução do agente.
    """

    linhas = []

    linhas.append("=" * 65)
    linhas.append("             RELATÓRIO DE EXECUÇÃO - ACCOUNTING AGENT")
    linhas.append("=" * 65)

    linhas.append("\n[1] STATUS DA EXECUÇÃO")
    linhas.append("-" * 65)
    linhas.append(f"Status: {resultado.get('status', 'Não informado')}")
    linhas.append(f"Motivo: {resultado.get('motivo', 'Não informado')}")
    linhas.append(f"Iterações: {resultado.get('voltas', 0)}")

    lancamento = resultado.get("lancamento")

    linhas.append("\n[2] RESUMO CONTÁBIL")
    linhas.append("-" * 65)

    if lancamento:
        debito = lancamento.get("debito", {})
        credito = lancamento.get("credito", {})

        linhas.append("Resultado: LANÇAMENTO CONFIRMADO")
        linhas.append("")
        linhas.append("DÉBITO")
        linhas.append(
            f"  Conta: {debito.get('codigo', '-')}"
            f" - {debito.get('descricao', '-')}"
        )
        linhas.append(f"  Valor: R$ {debito.get('valor', '-')}")
        linhas.append("")
        linhas.append("CRÉDITO")
        linhas.append(
            f"  Conta: {credito.get('codigo', '-')}"
            f" - {credito.get('descricao', '-')}"
        )
        linhas.append(f"  Valor: R$ {credito.get('valor', '-')}")
        linhas.append("")
        linhas.append(f"Histórico: {lancamento.get('historico', '-')}")

        validacao = lancamento.get("validacao", {})

        linhas.append("\nVALIDAÇÕES")
        linhas.append(
            f"  Contas existentes: "
            f"{'OK' if validacao.get('contas_existentes') else 'FALHOU'}"
        )
        linhas.append(
            f"  Partidas dobradas: "
            f"{'OK' if validacao.get('partidas_dobradas') else 'FALHOU'}"
        )

    else:
        linhas.append("Resultado: NENHUM LANÇAMENTO CONFIRMADO")
        linhas.append("O agente não confirmou o registro contábil.")

    linhas.append("\n[3] HISTÓRICO DE EXECUÇÃO")
    linhas.append("-" * 65)

    eventos = resultado.get("eventos", [])

    if not eventos:
        linhas.append("Nenhum evento registrado.")
    else:
        for indice, evento in enumerate(eventos, start=1):
            linhas.append(
                f"\nEvento {indice} | Iteração: "
                f"{evento.get('iteracao', '-')}"
            )

            ferramenta = evento.get("ferramenta", "Resposta do modelo")
            linhas.append(f"Ferramenta: {ferramenta}")

            if evento.get("entrada") is not None:
                linhas.append(f"Entrada: {evento['entrada']}")

            if evento.get("resultado") is not None:
                linhas.append(f"Resultado: {evento['resultado']}")

            if evento.get("erro"):
                linhas.append(f"Erro: {evento['erro']}")

    linhas.append("\n[4] CONCLUSÃO")
    linhas.append("-" * 65)

    if resultado.get("status") == "concluido" and lancamento:
        linhas.append(
            "A operação foi executada e o lançamento contábil "
            "foi confirmado pelas ferramentas."
        )
    else:
        linhas.append(
            "A execução não foi concluída com confirmação do lançamento."
        )

    linhas.append("\n" + "=" * 65)
    linhas.append("                  FIM DO RELATÓRIO")
    linhas.append("=" * 65)

    return "\n".join(linhas)


def test_executor_com_gemini_real():

    descricao = (
        "Paguei o aluguel do escritório referente a novembro "
        "de 2026, no valor de R$ 2.500,00, por transferência bancária."
    )

    print("\n" + "=" * 65)
    print("ETAPA 1 - PLANEJAMENTO DA OPERAÇÃO")
    print("=" * 65)

    plano = gerar_plano(descricao)

    print(plano.model_dump_json(indent=2))

    print("\n" + "=" * 65)
    print("ETAPA 2 - EXECUÇÃO DO AGENTE")
    print("=" * 65)

    resultado = executar_agente(
        descricao=descricao,
        plano=plano,
        espera=0,
    )

    print("\n" + "=" * 65)
    print("ETAPA 3 - RELATÓRIO CONSOLIDADO")
    print("=" * 65)

    relatorio = formatar_resultado_execucao(resultado)
    print("\n" + relatorio)

    print("\n" + "=" * 65)
    print("ETAPA 4 - VALIDAÇÃO AUTOMATIZADA")
    print("=" * 65)

    assert resultado["status"] == "concluido"
    assert resultado["motivo"] == "lancamento_confirmado"

    lancamento = resultado["lancamento"]

    assert lancamento["status"] == "registrado"
    assert lancamento["debito"]["codigo"] == "4.1.2"
    assert lancamento["credito"]["codigo"] == "1.1.2"
    assert lancamento["debito"]["valor"] == "2500.00"
    assert lancamento["credito"]["valor"] == "2500.00"

    print("Status da execução: OK")
    print("Conta de débito: OK")
    print("Conta de crédito: OK")
    print("Valor do lançamento: OK")
    print("Partidas dobradas: OK")
    print("\nTODAS AS VALIDAÇÕES PASSARAM!")
