import csv
import json
import re
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple, Optional
from uuid import uuid4

from openpyxl import Workbook
from openpyxl.styles import Font


PASTA_DADOS = Path(__file__).resolve().parent / "dados"
PLANILHA_TRATADA = PASTA_DADOS / "pedidos_tratados.xlsx"
ABA_PEDIDOS = "Pedidos tratados"
FORMATOS_DATA = ("%d/%m/%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M")
SEM_CADASTRO = "Não identificada"


class Pedido(NamedTuple):
    id_pedido: str
    id_parceiro: str
    data_pedido: datetime
    valor_itens: Decimal
    status: str
    nome_fantasia: Optional[str]
    categoria: str
    bairro: Optional[str]
    cidade: str
    uf: Optional[str]
    ativo: Optional[bool]


def ler_parceiros(caminho):
    with caminho.open(encoding="utf-8-sig") as arquivo:
        cadastro = json.load(arquivo)

    parceiros = {}
    for parceiro in cadastro:
        categoria = parceiro["categoria"].strip().lower()
        if categoria == "farmacia":
            categoria = "farmácia"
        endereco = parceiro["endereco"]
        parceiros[parceiro["id"]] = {
            "nome_fantasia": parceiro["nome_fantasia"],
            "categoria": categoria.title(),
            "bairro": endereco["bairro"],
            "cidade": endereco["cidade"],
            "uf": endereco["uf"],
            "ativo": parceiro["ativo"],
        }
    return parceiros


def ler_data(texto):
    for formato in FORMATOS_DATA:
        try:
            return datetime.strptime(texto.strip(), formato)
        except ValueError:
            continue
    raise ValueError(f"Data fora dos formatos esperados: {texto!r}")


def tratar_pedidos(caminho, parceiros):
    parceiro_ausente = {
        "nome_fantasia": None,
        "categoria": SEM_CADASTRO,
        "bairro": None,
        "cidade": SEM_CADASTRO,
        "uf": None,
        "ativo": None,
    }
    pedidos = []
    linhas_vistas = set()
    duplicatas = invalidos = sem_parceiro = 0

    with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
        linhas_originais = arquivo.readlines()

    leitor = csv.reader(linhas_originais, delimiter=";")
    cabecalho = next(leitor)
    inicio = leitor.line_num
    for campos in leitor:
        # A deduplicação usa o texto original, antes de padronizar os campos.
        texto_original = "".join(linhas_originais[inicio:leitor.line_num]).rstrip("\r\n")
        inicio = leitor.line_num
        if not campos:
            continue
        if texto_original in linhas_vistas:
            duplicatas += 1
            continue
        linhas_vistas.add(texto_original)

        registro = dict(zip(cabecalho, campos))
        id_pedido = registro["id_pedido"]
        id_parceiro = registro["id_parceiro"]
        if not re.fullmatch(r"PD[0-9]{6}", id_pedido) or not re.fullmatch(r"P[0-9]{3}", id_parceiro):
            raise ValueError(f"Identificador fora do formato esperado: {id_pedido!r}, {id_parceiro!r}")

        # A remoção de R$ preserva o sinal em valores como '-R$ 76,56'.
        valor_texto = "".join(registro["valor_itens"].replace("R$", "").split())
        valor = Decimal(valor_texto.replace(",", "."))
        if valor <= 0:
            invalidos += 1
            continue

        parceiro = parceiros.get(id_parceiro)
        if parceiro is None:
            sem_parceiro += 1
            parceiro = parceiro_ausente

        pedidos.append(Pedido(
            id_pedido=id_pedido,
            id_parceiro=id_parceiro,
            data_pedido=ler_data(registro["data_pedido"]),
            valor_itens=valor,
            status=registro["status"].strip().lower(),
            **parceiro,
        ))

    print(f"Linhas no CSV: {len(pedidos) + duplicatas + invalidos}")
    print(f"Duplicatas removidas: {duplicatas}")
    print(f"Pedidos inválidos após deduplicar: {invalidos}")
    print(f"Pedidos válidos: {len(pedidos)}")
    print(f"Pedidos válidos sem cadastro de parceiro: {sem_parceiro}")
    return pedidos


def salvar_planilha(pedidos, caminho):
    planilha = Workbook()
    aba = planilha.active
    aba.title = ABA_PEDIDOS
    aba.append(Pedido._fields)
    for numero_linha, pedido in enumerate(pedidos, start=2):
        for numero_coluna, valor in enumerate(pedido, start=1):
            celula = aba.cell(numero_linha, numero_coluna, valor)
            if isinstance(valor, str):
                celula.data_type = "s"
        aba.cell(numero_linha, 3).number_format = "dd/mm/yyyy hh:mm:ss"
        aba.cell(numero_linha, 4).number_format = '"R$" #,##0.00'

    aba.freeze_panes = "A2"
    aba.auto_filter.ref = aba.dimensions
    for celula in aba[1]:
        celula.font = Font(bold=True)
    for coluna, largura in zip("ABCDEFGHIJK", (14, 14, 24, 15, 14, 26, 20, 20, 20, 8, 9)):
        aba.column_dimensions[coluna].width = largura

    # Só substitui a versão anterior depois de gravar todo o arquivo.
    temporario = caminho.with_name(f".{caminho.stem}-{uuid4().hex}.tmp")
    try:
        planilha.save(temporario)
        temporario.replace(caminho)
    finally:
        temporario.unlink(missing_ok=True)


def main():
    parceiros = ler_parceiros(PASTA_DADOS / "parceiros.json")
    pedidos = tratar_pedidos(PASTA_DADOS / "pedidos.csv", parceiros)
    salvar_planilha(pedidos, PLANILHA_TRATADA)
    print(f"Planilha salva em {PLANILHA_TRATADA}")


if __name__ == "__main__":
    main()
