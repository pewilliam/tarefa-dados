from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal

from openpyxl import load_workbook

from tratar_pedidos import ABA_PEDIDOS, PLANILHA_TRATADA


CHUTE_VALOR_MEDIO = Decimal("60.00")


@dataclass
class Resumo:
    pedidos: int = 0
    entregues: int = 0
    cancelados: int = 0
    gmv: Decimal = Decimal("0.00")

    def adicionar(self, status, valor):
        self.pedidos += 1
        if status == "entregue":
            self.entregues += 1
            self.gmv += valor
        elif status == "cancelado":
            self.cancelados += 1

    def ticket_medio(self):
        if self.entregues:
            return self.gmv / self.entregues
        return None

    def linha(self, cidade):
        taxa = Decimal(self.cancelados) * 100 / self.pedidos if self.pedidos else None
        return (
            cidade,
            self.pedidos,
            self.entregues,
            self.cancelados,
            f"{numero_br(taxa)}%" if taxa is not None else "—",
            reais(self.gmv),
            reais(self.ticket_medio()),
        )


def numero_br(numero):
    return f"{numero:,.2f}".translate(str.maketrans(",.", ".,"))


def reais(valor):
    if valor is None:
        return "—"
    sinal = "-" if valor < 0 else ""
    return f"{sinal}R$ {numero_br(abs(valor))}"


def imprimir_tabela(cabecalho, linhas):
    linhas = [cabecalho, *(tuple(map(str, linha)) for linha in linhas)]
    larguras = [max(map(len, coluna)) for coluna in zip(*linhas)]
    for linha in linhas:
        print("  ".join(celula.ljust(largura) for celula, largura in zip(linha, larguras)).rstrip())


def ler_pedidos_tratados():
    if not PLANILHA_TRATADA.exists():
        raise FileNotFoundError("Execute tratar_pedidos.py para gerar dados/pedidos_tratados.xlsx.")
    planilha = load_workbook(PLANILHA_TRATADA, read_only=True, data_only=True)
    try:
        linhas = planilha[ABA_PEDIDOS].values
        cabecalho = next(linhas)
        for linha in linhas:
            yield dict(zip(cabecalho, linha))
    finally:
        planilha.close()


def analisar_por_cidade(pedidos):
    total = Resumo()
    por_cidade = defaultdict(Resumo)

    for pedido in pedidos:
        valor = Decimal(str(pedido["valor_itens"]))
        status = pedido["status"]
        cidade = pedido["cidade"]

        total.adicionar(status, valor)
        por_cidade[cidade].adicionar(status, valor)

    print("\n1 a 3. Pedidos, taxa de cancelamento, GMV e ticket médio")
    linhas_cidade = [resumo.linha(cidade) for cidade, resumo in sorted(por_cidade.items())]
    linhas_cidade.append(total.linha("Total"))
    imprimir_tabela(
        ("Cidade", "Pedidos", "Entregues", "Cancelados", "Taxa de cancelamento", "GMV", "Ticket médio"),
        linhas_cidade,
    )
    return total


def gmv_do_pedido(pedido):
    if pedido["status"] == "entregue":
        return Decimal(str(pedido["valor_itens"]))
    return Decimal("0.00")


def analisar_gmv_por_categoria(pedidos):
    por_categoria = defaultdict(lambda: Decimal("0.00"))
    for pedido in pedidos:
        por_categoria[pedido["categoria"]] += gmv_do_pedido(pedido)

    print("\n4. GMV por categoria")
    categorias = sorted(por_categoria, key=lambda categoria: (-por_categoria[categoria], categoria))
    imprimir_tabela(("Categoria", "GMV"), [(categoria, reais(por_categoria[categoria])) for categoria in categorias])


def analisar_maiores_parceiros_por_gmv(pedidos):
    por_parceiro = defaultdict(lambda: Decimal("0.00"))
    nomes_parceiros = {}
    for pedido in pedidos:
        id_parceiro = pedido["id_parceiro"]
        nomes_parceiros[id_parceiro] = pedido["nome_fantasia"] or "Não identificado"
        por_parceiro[id_parceiro] += gmv_do_pedido(pedido)

    print("\n5. Cinco parceiros com maior GMV")
    ranking = sorted(por_parceiro, key=lambda id_parceiro: (-por_parceiro[id_parceiro], id_parceiro))[:5]
    linhas_ranking = []
    for id_parceiro in ranking:
        linhas_ranking.append((id_parceiro, nomes_parceiros[id_parceiro], reais(por_parceiro[id_parceiro])))
    imprimir_tabela(("ID", "Nome", "GMV"), linhas_ranking)


def analisar_dias_com_mais_pedidos(pedidos):
    por_dia = Counter(pedido["data_pedido"].date() for pedido in pedidos)

    print("\n6. Dia com mais pedidos válidos")
    maior_contagem = max(por_dia.values(), default=0)
    dias_pico = [(dia.strftime("%d/%m/%Y"), contagem) for dia, contagem in sorted(por_dia.items())
                 if contagem == maior_contagem]
    imprimir_tabela(("Dia", "Pedidos"), dias_pico)


def comparar_ticket_com_chute(ticket):
    print("\nComparação com o chute feito após olhar as primeiras 20 linhas")
    print(f"Chute: {reais(CHUTE_VALOR_MEDIO)}")
    print(f"Ticket médio real: {reais(ticket)}")
    if ticket is not None:
        print(f"Diferença (real menos chute): {reais(ticket - CHUTE_VALOR_MEDIO)}")


def main():
    pedidos = list(ler_pedidos_tratados())
    total = analisar_por_cidade(pedidos)
    analisar_gmv_por_categoria(pedidos)
    analisar_maiores_parceiros_por_gmv(pedidos)
    analisar_dias_com_mais_pedidos(pedidos)
    comparar_ticket_com_chute(total.ticket_medio())


if __name__ == "__main__":
    main()
