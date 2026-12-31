
from pydantic import BaseModel, Field


class PlanoOperacao(BaseModel):
    """Representa o planejamento de uma operação contábil."""

    objetivo: str = Field(
        description="Objetivo principal da operação contábil."
    )

    operacao: str = Field(
        description="Descrição resumida da operação identificada."
    )

    etapas: list[str] = Field(
        min_length=1,
        description=(
            "Lista ordenada de etapas necessárias para resolver "
            "a operação, antes de executar qualquer lançamento."
        )
    )

    justificativa: str = Field(
        description="Justificativa para a sequência de etapas escolhida."
    )
