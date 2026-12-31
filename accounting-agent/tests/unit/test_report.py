
from accounting_agent.agents.report import formatar_resultado_execucao


def test_formatar_resultado_execucao_com_lancamento():
    resultado = {
        "status": "concluido",
        "motivo": "lancamento_confirmado",
        "voltas": 4,
        "lancamento": {
            "status": "registrado",
            "debito": {
                "codigo": "4.1.2",
                "descricao": "Despesa com aluguel",
                "valor": "2500.00",
            },
            "credito": {
                "codigo": "1.1.2",
                "descricao": "Bancos conta movimento",
                "valor": "2500.00",
            },
            "valor_total": "2500.00",
            "historico": "Pagamento de aluguel de novembro de 2026",
            "validacao": {
                "contas_existentes": True,
                "partidas_dobradas": True,
            },
        },
        "eventos": [
            {
                "iteracao": 1,
                "ferramenta": "consultar_plano_de_contas",
                "argumentos": {"termo": "aluguel"},
                "status": "success",
                "resultado": (
                    '[{"code": "4.1.2", '
                    '"description": "Despesa com aluguel", '
                    '"nature": "Despesa"}]'
                ),
            }
        ],
    }

    relatorio = formatar_resultado_execucao(resultado)

    assert "RESUMO CONTÁBIL" in relatorio
    assert "R$ 2.500,00" in relatorio
    assert "4.1.2 - Despesa com aluguel" in relatorio
    assert "1.1.2 - Bancos conta movimento" in relatorio
    assert "HISTÓRICO DE EXECUÇÃO" in relatorio
    assert "Iteração 1" in relatorio
    assert "CONCLUÍDO" in relatorio
