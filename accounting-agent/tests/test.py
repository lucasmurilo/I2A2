"""from accounting_agent.tools.chart_of_accounts import consultar_plano_de_contas

resultado = consultar_plano_de_contas("aluguel")

print("Resultado da consulta:")
print(resultado)"""

from accounting_agent.tools.register_transaction import registrar_lancamento

resultado = registrar_lancamento(
    conta_debito="4.1.2",
    conta_credito="1.1.2",
    valor="2500.00",
    historico="Pagamento do aluguel de novembro de 2026",
)

print(resultado)