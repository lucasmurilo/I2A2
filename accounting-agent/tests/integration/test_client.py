
from accounting_agent.llm.client import criar_llm

llm = criar_llm()

resposta = llm.invoke(
    "Explique em uma frase o que é uma partida dobrada."
)

print("Resposta do Gemini:")
print(resposta.content)
