from accounting_agent.skills.config import obter_configuracao
from langchain_google_genai import ChatGoogleGenerativeAI

config = obter_configuracao()

llm = ChatGoogleGenerativeAI(
    model=config["model"],
    google_api_key=config["api_key"],
   # temperature=0,
)

try:
    resposta = llm.invoke("Responda apenas: conexão OK")
    print("Conexão com Gemini estabelecida!")
    print("Resposta:", resposta.content)

except Exception as erro:
    print("Falha na conexão com Gemini.")
    print("Tipo do erro:", type(erro).__name__)
    print("Detalhes:", str(erro))