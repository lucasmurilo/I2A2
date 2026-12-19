
from decimal import Decimal, InvalidOperation

from accounting_agent.tools.chart_of_accounts import CHART_OF_ACCOUNTS


def registrar_lancamento(
    conta_debito: str,
    conta_credito: str,
    valor: Decimal | str | int,
    historico: str,
) -> dict:
    """
    Valida e registra um lançamento contábil em memória.
    """

    # 1. Validar o histórico
    if not isinstance(historico, str) or not historico.strip():
        raise ValueError("O histórico não pode ser vazio.")

    # 2. Localizar as contas pelo código exato
    contas = {
        conta.code: conta
        for conta in CHART_OF_ACCOUNTS
    }

    if conta_debito not in contas:
        raise ValueError(f"Conta de débito inexistente: {conta_debito}")

    if conta_credito not in contas:
        raise ValueError(f"Conta de crédito inexistente: {conta_credito}")

    # 3. Validar o valor
    try:
        valor_decimal = Decimal(str(valor))
    except (InvalidOperation, ValueError):
        raise ValueError("O valor informado não é válido.")

    if not valor_decimal.is_finite() or valor_decimal <= 0:
        raise ValueError("O valor deve ser positivo e válido.")

    if valor_decimal != valor_decimal.quantize(Decimal("0.01")):
        raise ValueError("O valor deve ter no máximo duas casas decimais.")

    # 4. Montar o lançamento
    valor_formatado = str(valor_decimal.quantize(Decimal("0.01")))

    lancamento = {
        "status": "registrado",
        "debito": {
            "codigo": contas[conta_debito].code,
            "descricao": contas[conta_debito].description,
            "valor": valor_formatado,
        },
        "credito": {
            "codigo": contas[conta_credito].code,
            "descricao": contas[conta_credito].description,
            "valor": valor_formatado,
        },
        "valor_total": valor_formatado,
        "historico": historico.strip(),
        "validacao": {
            "contas_existentes": True,
            "partidas_dobradas": True,
        },
    }

    return lancamento
