
import json
from decimal import Decimal


def formatar_moeda(valor):
    valor = Decimal(str(valor))
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_resultado_execucao(resultado: dict) -> str:
    linhas = []

    status = resultado.get("status", "desconhecido")
    motivo = resultado.get("motivo", "não informado")
    voltas = resultado.get("voltas", 0)

    concluido = status == "concluido"

    linhas.append("=" * 65)
    linhas.append("                 ACCOUNTING AGENT 0.4")
    linhas.append("=" * 65)
    linhas.append(
        f"STATUS: {'CONCLUÍDO' if concluido else status.upper()}"
    )
    linhas.append(f"MOTIVO: {motivo}")
    linhas.append(f"ITERAÇÕES: {voltas}")

    lancamento = resultado.get("lancamento")

    if lancamento:
        debito = lancamento["debito"]
        credito = lancamento["credito"]
        validacao = lancamento.get("validacao", {})

        linhas.extend([
            "",
            "-" * 65,
            "RESUMO CONTÁBIL",
            "-" * 65,
            f"Débito:  {debito['codigo']} - {debito['descricao']}",
            f"         {formatar_moeda(debito['valor'])}",
            "",
            f"Crédito: {credito['codigo']} - {credito['descricao']}",
            f"         {formatar_moeda(credito['valor'])}",
            "",
            f"Valor total: {formatar_moeda(lancamento['valor_total'])}",
            f"Histórico: {lancamento['historico']}",
            "",
            "VALIDAÇÕES:",
            f"  Contas existentes: "
            f"{'OK' if validacao.get('contas_existentes') else 'FALHOU'}",
            f"  Partidas dobradas: "
            f"{'OK' if validacao.get('partidas_dobradas') else 'FALHOU'}",
        ])
    else:
        linhas.extend([
            "",
            "RESUMO CONTÁBIL",
            "Nenhum lançamento foi confirmado.",
        ])

    linhas.extend([
        "",
        "-" * 65,
        "HISTÓRICO DE EXECUÇÃO",
        "-" * 65,
    ])

    eventos = resultado.get("eventos", [])

    if not eventos:
        linhas.append("Nenhum evento registrado.")

    for evento in eventos:
        iteracao = evento.get("iteracao", "?")
        ferramenta = evento.get("ferramenta", "desconhecida")
        status_evento = evento.get("status", "desconhecido")
        argumentos = evento.get("argumentos", {})
        retorno = evento.get("resultado", "")

        linhas.append(
            f"\nIteração {iteracao} | {ferramenta} | "
            f"{status_evento.upper()}"
        )

        linhas.append(
            "  Entrada: " +
            json.dumps(argumentos, ensure_ascii=False)
        )

        # Apresenta um resumo legível do retorno da ferramenta.
        try:
            dados = json.loads(retorno)

            if isinstance(dados, list):
                for conta in dados:
                    linhas.append(
                        f"  Conta encontrada: {conta['code']} - "
                        f"{conta['description']} ({conta['nature']})"
                    )

            elif isinstance(dados, dict):
                linhas.append(
                    f"  Resultado: {dados.get('status', 'sem status')}"
                )

        except (json.JSONDecodeError, TypeError):
            linhas.append(f"  Resultado: {retorno}")

    linhas.extend([
        "",
        "=" * 65,
        "FIM DO RELATÓRIO",
        "=" * 65,
    ])

    return "\n".join(linhas)
