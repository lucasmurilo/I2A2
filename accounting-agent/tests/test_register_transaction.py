
import pytest
from decimal import Decimal

from accounting_agent.tools.register_transaction import registrar_lancamento


def test_registrar_lancamento_aluguel():
    resultado = registrar_lancamento(
        conta_debito="4.1.2",
        conta_credito="1.1.2",
        valor="2500.00",
        historico="Pagamento do aluguel de novembro de 2026",
    )

    assert resultado["status"] == "registrado"
    assert resultado["debito"]["codigo"] == "4.1.2"
    assert resultado["credito"]["codigo"] == "1.1.2"
    assert Decimal(resultado["debito"]["valor"]) == Decimal("2500.00")
    assert Decimal(resultado["credito"]["valor"]) == Decimal("2500.00")
    assert resultado["validacao"]["partidas_dobradas"] is True


def test_conta_debito_inexistente():
    with pytest.raises(ValueError):
        registrar_lancamento(
            conta_debito="9.9.9",
            conta_credito="1.1.2",
            valor="2500.00",
            historico="Teste",
        )


def test_conta_credito_inexistente():
    with pytest.raises(ValueError):
        registrar_lancamento(
            conta_debito="4.1.2",
            conta_credito="9.9.9",
            valor="2500.00",
            historico="Teste",
        )


def test_valor_zero():
    with pytest.raises(ValueError):
        registrar_lancamento(
            conta_debito="4.1.2",
            conta_credito="1.1.2",
            valor="0",
            historico="Teste",
        )


def test_valor_negativo():
    with pytest.raises(ValueError):
        registrar_lancamento(
            conta_debito="4.1.2",
            conta_credito="1.1.2",
            valor="-100",
            historico="Teste",
        )


def test_historico_vazio():
    with pytest.raises(ValueError):
        registrar_lancamento(
            conta_debito="4.1.2",
            conta_credito="1.1.2",
            valor="2500.00",
            historico=" ",
        )
