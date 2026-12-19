import os
from dotenv import load_dotenv

# Carrega as variáveis definidas no arquivo .env
load_dotenv()


def obter_configuracao() -> dict:
    """
    Recupera e valida as configurações necessárias para executar o agente.
    """

    api_key = os.getenv("GOOGLE_API_KEY")
    model = os.getenv("GOOGLE_MODEL", "gemini-3.5-flash-lite")

    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY não encontrada. Verifique o arquivo .env."
        )

    return {
        "api_key": api_key,
        "model": model,
    }