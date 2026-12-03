"""Camada de persistência (SQLite) do gastos-cli."""

from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass
from datetime import date
from pathlib import Path

DEFAULT_DB = Path.home() / ".gastos" / "gastos.db"
_MES_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


@dataclass(frozen=True)
class Gasto:
    id: int
    valor: float
    categoria: str
    descricao: str
    data: str


def validar_mes(mes: str | None) -> str | None:
    if mes is not None and not _MES_RE.match(mes):
        raise ValueError("mês inválido, use o formato AAAA-MM (ex.: 2026-12)")
    return mes


class Repositorio:
    def __init__(self, caminho: str | Path = DEFAULT_DB) -> None:
        caminho = str(caminho)
        if caminho != ":memory:":
            Path(caminho).parent.mkdir(parents=True, exist_ok=True)
        self._con = sqlite3.connect(caminho)
        self._con.execute(
            """
            CREATE TABLE IF NOT EXISTS gastos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                valor_centavos INTEGER NOT NULL CHECK (valor_centavos > 0),
                categoria TEXT NOT NULL,
                descricao TEXT NOT NULL DEFAULT '',
                data TEXT NOT NULL
            )
            """
        )
        self._con.commit()

    def adicionar(
        self,
        valor: float,
        categoria: str,
        descricao: str = "",
        data: str | None = None,
    ) -> Gasto:
        if valor <= 0:
            raise ValueError("o valor deve ser maior que zero")
        categoria = categoria.strip().lower()
        if not categoria:
            raise ValueError("a categoria não pode ser vazia")
        data = data or date.today().isoformat()
        date.fromisoformat(data)
        centavos = round(valor * 100)
        cur = self._con.execute(
            "INSERT INTO gastos (valor_centavos, categoria, descricao, data) "
            "VALUES (?, ?, ?, ?)",
            (centavos, categoria, descricao.strip(), data),
        )
        self._con.commit()
        return Gasto(cur.lastrowid, centavos / 100, categoria, descricao.strip(), data)

    def _filtro(self, mes: str | None, categoria: str | None):
        where, params = [], []
        if validar_mes(mes):
            where.append("substr(data, 1, 7) = ?")
            params.append(mes)
        if categoria:
            where.append("categoria = ?")
            params.append(categoria.strip().lower())
        clausula = f"WHERE {' AND '.join(where)}" if where else ""
        return clausula, params

    def listar(self, mes: str | None = None, categoria: str | None = None) -> list[Gasto]:
        clausula, params = self._filtro(mes, categoria)
        linhas = self._con.execute(
            f"SELECT id, valor_centavos, categoria, descricao, data FROM gastos "
            f"{clausula} ORDER BY data DESC, id DESC",
            params,
        ).fetchall()
        return [Gasto(i, v / 100, c, d, dt) for i, v, c, d, dt in linhas]

    def remover(self, gasto_id: int) -> bool:
        cur = self._con.execute("DELETE FROM gastos WHERE id = ?", (gasto_id,))
        self._con.commit()
        return cur.rowcount > 0

    def total(self, mes: str | None = None) -> float:
        clausula, params = self._filtro(mes, None)
        (soma,) = self._con.execute(
            f"SELECT COALESCE(SUM(valor_centavos), 0) FROM gastos {clausula}", params
        ).fetchone()
        return soma / 100

    def resumo_por_categoria(self, mes: str | None = None) -> dict[str, float]:
        clausula, params = self._filtro(mes, None)
        linhas = self._con.execute(
            f"SELECT categoria, SUM(valor_centavos) FROM gastos {clausula} "
            f"GROUP BY categoria ORDER BY SUM(valor_centavos) DESC",
            params,
        ).fetchall()
        return {cat: soma / 100 for cat, soma in linhas}

    def fechar(self) -> None:
        self._con.close()
