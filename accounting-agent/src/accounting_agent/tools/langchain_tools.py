
import json
from decimal import Decimal

from pydantic import BaseModel, Field
from langchain_core.tools import tool

from accounting_agent.tools.chart_of_accounts import (
    consultar_plano_de_contas as consultar_contas,
)
from accounting_agent.tools.register_transaction import (
    registrar_lancamento as registrar,
)


class ErroFerramenta(Exception):
    """Erro previsível de validação ou regra de negócio."""


class ErroTransitorio(Exception):
    """Erro temporário que pode permitir uma nova tentativa."""


class RegistrarLancamentoArgs(BaseModel):
    conta_debito: str = Field(
        description="Código da conta que receberá o débito."
    )
    conta_credito: str = Field(
        description="Código da conta que receberá o crédito."
    )
    valor: Decimal = Field(
        gt=0,
        description="Valor do lançamento em reais, maior que zero."
    )
    historico: str = Field(
        min_length=1,
        description="Descrição objetiva da operação contábil."
    )


@tool("consultar_plano_de_contas")
def consultar_plano_de_contas_tool(termo: str) -> str:
    """Consulta contas contábeis por código ou descrição.

    Args:
        termo: Código ou parte da descrição da conta procurada.
    """
    try:
        resultados = consultar_contas(termo)

        if not resultados:
            raise ErroFerramenta(
                f"Nenhuma conta encontrada para o termo: {termo}"
            )

        return json.dumps(resultados, ensure_ascii=False)

    except ValueError as erro:
        raise ErroFerramenta(str(erro)) from erro


@tool(
    "registrar_lancamento",
    args_schema=RegistrarLancamentoArgs
)
def registrar_lancamento_tool(
    conta_debito: str,
    conta_credito: str,
    valor: Decimal,
    historico: str,
) -> str:
    """Valida e registra um lançamento contábil em partidas dobradas."""
    try:
        resultado = registrar(
            conta_debito=conta_debito,
            conta_credito=conta_credito,
            valor=valor,
            historico=historico,
        )

        return json.dumps(resultado, ensure_ascii=False)

    except ValueError as erro:
        raise ErroFerramenta(str(erro)) from erro


FERRAMENTAS = {
    consultar_plano_de_contas_tool.name: consultar_plano_de_contas_tool,
    registrar_lancamento_tool.name: registrar_lancamento_tool,
}
