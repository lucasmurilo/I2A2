from accounting_agent.llm.client import criar_llm


def test_cliente_gemini_responde():
    # Arrange: cria o cliente do modelo
    llm = criar_llm()

    # Act: envia uma pergunta ao Gemini
    resposta = llm.invoke(
        "Explique em uma frase o que é uma partida dobrada."
    )

    # Assert: verifica se o modelo retornou conteúdo
    assert resposta is not None
    assert resposta.content

    print("\nResposta do Gemini:")
    print(resposta.content)