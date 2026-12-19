
from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class Account:
    code: str #Código da operacao Ex 4.1.2
    description: str  # Descrição da operação Ex. Despesa com aluguel
    nature: str # Natureza da opercao 


# Plano de contas simplificado do desafio I2A2
CHART_OF_ACCOUNTS = [
    Account("1.1.1", "Caixa", "Ativo"),
    Account("1.1.2", "Bancos conta movimento", "Ativo"),
    Account("1.1.3", "Clientes (duplicatas a receber)", "Ativo"),
    Account("2.1.1", "Fornecedores", "Passivo"),
    Account("3.1.1", "Receita de serviços", "Receita"),
    Account("4.1.1", "Despesa com material de escritório", "Despesa"),
    Account("4.1.2", "Despesa com aluguel", "Despesa"),
]


def consultar_plano_de_contas(termo: str) -> list[dict]:
    """
    Consulta o plano de contas por código ou descrição.

    Args:
        termo: Código ou descrição da conta procurada.

    Returns:
        Lista de contas encontradas.
    """

    if not termo or not termo.strip():
        raise ValueError("O termo de consulta não pode ser vazio.")

    termo = termo.strip().casefold()

    resultados = [
        asdict(conta)
        for conta in CHART_OF_ACCOUNTS
        if termo in conta.code.casefold()
        or termo in conta.description.casefold()
    ]

    return resultados
