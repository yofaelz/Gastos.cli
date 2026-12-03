"""Interface de linha de comando do gastos-cli."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .db import DEFAULT_DB, Repositorio


def brl(valor: float) -> str:
    """Formata como moeda brasileira: R$ 1.234,56."""
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="gastos", description="Controle de gastos pelo terminal.")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    p.add_argument("--db", type=Path, default=DEFAULT_DB, help="caminho do banco SQLite")
    sub = p.add_subparsers(dest="comando", required=True)

    add = sub.add_parser("add", help="registrar um gasto")
    add.add_argument("valor", type=float)
    add.add_argument("categoria")
    add.add_argument("-d", "--descricao", default="")
    add.add_argument("--data", help="AAAA-MM-DD (padrão: hoje)")

    ls = sub.add_parser("list", help="listar gastos")
    ls.add_argument("--mes", help="filtrar por mês (AAAA-MM)")
    ls.add_argument("--categoria")

    rm = sub.add_parser("remove", help="remover um gasto pelo id")
    rm.add_argument("id", type=int)

    rs = sub.add_parser("summary", help="resumo por categoria")
    rs.add_argument("--mes", help="filtrar por mês (AAAA-MM)")
    return p


def main(argv: list[str] | None = None) -> int:
    args = construir_parser().parse_args(argv)
    repo = Repositorio(args.db)
    try:
        if args.comando == "add":
            g = repo.adicionar(args.valor, args.categoria, args.descricao, args.data)
            print(f"Gasto #{g.id} registrado: {brl(g.valor)} em {g.categoria} ({g.data})")
        elif args.comando == "list":
            gastos = repo.listar(args.mes, args.categoria)
            if not gastos:
                print("Nenhum gasto encontrado.")
            for g in gastos:
                print(f"#{g.id:<4} {g.data}  {g.categoria:<14} {brl(g.valor):>14}  {g.descricao}")
        elif args.comando == "remove":
            ok = repo.remover(args.id)
            print("Removido." if ok else "Gasto não encontrado.")
            return 0 if ok else 1
        elif args.comando == "summary":
            resumo = repo.resumo_por_categoria(args.mes)
            for cat, soma in resumo.items():
                print(f"{cat:<14} {brl(soma):>14}")
            print("-" * 29)
            print(f"{'TOTAL':<14} {brl(repo.total(args.mes)):>14}")
    except ValueError as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 2
    finally:
        repo.fechar()
    return 0
