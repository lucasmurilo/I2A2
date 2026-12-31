from accounting_agent.skills.config import obter_configuracao


def test_obter_configuracao(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "chave_teste")
    monkeypatch.setenv("GOOGLE_MODEL", "gemini-modelo-teste")

    config = obter_configuracao()

    assert config["api_key"] == "chave_teste"
    assert config["model"] == "gemini-modelo-teste"


def test_erro_quando_api_key_nao_existe(monkeypatch):
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)

    try:
        obter_configuracao()
    except ValueError as erro:
        assert "GOOGLE_API_KEY" in str(erro)
    else:
        assert False, "Deveria ter ocorrido um ValueError."