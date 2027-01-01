
from langchain_google_genai import ChatGoogleGenerativeAI

from accounting_agent.skills.config import obter_configuracao


def criar_llm() -> ChatGoogleGenerativeAI:
    """
    Inicializa e retorna o modelo Gemini configurado para o agente.
    """

    config = obter_configuracao()

    llm = ChatGoogleGenerativeAI(
        model=config["model"],
        google_api_key=config["api_key"],
        #temperature=0,
    )

    return llm
