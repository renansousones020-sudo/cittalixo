"""Camada de acesso ao banco do CittaLixo.

- Sem ``DATABASE_URL``: usa SQLite local (``cittalixo.db``), ideal para desenvolvimento e testes.
- Com ``DATABASE_URL`` (ex.: ``postgresql://usuario:senha@host/banco``): usa PostgreSQL.

O restante do código escreve SQL no estilo SQLite (placeholders ``?`` e ``:nome``,
``cursor.lastrowid``, ``PRAGMA table_info``). Esta camada traduz isso para PostgreSQL
de forma transparente, então ``main.py`` não precisa saber qual banco está em uso.
"""

import os
import re
import sqlite3
from typing import Any, Callable, Optional

DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
USA_POSTGRES = DATABASE_URL.lower().startswith(("postgres://", "postgresql://"))

_RE_INSERT_TABELA = re.compile(r"^\s*INSERT\s+INTO\s+(pontos|denuncias|catatreco)\b", re.IGNORECASE)
_RE_PRAGMA_TABLE_INFO = re.compile(r"^\s*PRAGMA\s+table_info\((\w+)\)\s*;?\s*$", re.IGNORECASE)
_RE_NOME_PARAM = re.compile(r":(\w+)")

# Função norm_txt equivalente à do SQLite (minúsculas + sem acentos).
_ACENTOS = "áàâãäåéèêëíìîïóòôõöúùûüçñ"
_SEM_ACENTOS = "aaaaaaeeeeiiiiooooouuuucn"
_SQL_NORM_TXT = f"""
CREATE OR REPLACE FUNCTION norm_txt(texto TEXT) RETURNS TEXT AS $$
    SELECT btrim(translate(lower(COALESCE(texto, '')), '{_ACENTOS}', '{_SEM_ACENTOS}'))
$$ LANGUAGE SQL IMMUTABLE
"""


def _traduzir_sql_postgres(sql: str, params: Any) -> tuple:
    """Converte SQL estilo SQLite para o dialeto aceito pelo psycopg/PostgreSQL."""
    m = _RE_PRAGMA_TABLE_INFO.match(sql)
    if m:
        return (
            "SELECT column_name AS name FROM information_schema.columns "
            "WHERE table_schema = current_schema() AND table_name = %s ORDER BY ordinal_position",
            (m.group(1),),
        )

    if params is not None:
        sql = sql.replace("%", "%%")
    sql = re.sub(r"INTEGER\s+PRIMARY\s+KEY\s+AUTOINCREMENT", "SERIAL PRIMARY KEY", sql, flags=re.IGNORECASE)
    sql = re.sub(r"\bREAL\b", "DOUBLE PRECISION", sql)

    if isinstance(params, dict):
        sql = _RE_NOME_PARAM.sub(
            lambda mm: f"%({mm.group(1)})s" if mm.group(1) in params else mm.group(0), sql
        )
    else:
        sql = sql.replace("?", "%s")
    return sql, params


class _CursorPg:
    """Cursor com a mesma interface usada pelo main.py (execute encadeável e lastrowid)."""

    def __init__(self, cursor):
        self._cur = cursor
        self.lastrowid: Optional[int] = None

    def execute(self, sql: str, params: Any = None):
        sql, params = _traduzir_sql_postgres(sql, params)
        inserindo = bool(_RE_INSERT_TABELA.match(sql))
        if inserindo and "returning" not in sql.lower():
            sql = sql.rstrip().rstrip(";") + " RETURNING id"
        self._cur.execute(sql, params)
        if inserindo:
            linha = self._cur.fetchone()
            self.lastrowid = linha["id"] if linha else None
        return self

    def fetchone(self):
        return self._cur.fetchone()

    def fetchall(self):
        return self._cur.fetchall()

    def close(self) -> None:
        self._cur.close()


class _ConexaoPg:
    def __init__(self, conn):
        self._conn = conn

    def cursor(self) -> _CursorPg:
        return _CursorPg(self._conn.cursor())

    def execute(self, sql: str, params: Any = None) -> _CursorPg:
        return self.cursor().execute(sql, params)

    def commit(self) -> None:
        self._conn.commit()

    def rollback(self) -> None:
        self._conn.rollback()

    def close(self) -> None:
        self._conn.close()


def conectar(sqlite_path: str, normalizar: Callable[[Optional[str]], str]):
    """Abre uma conexão (PostgreSQL se DATABASE_URL estiver definida, senão SQLite)."""
    if USA_POSTGRES:
        import psycopg
        from psycopg.rows import dict_row

        conn = _ConexaoPg(psycopg.connect(DATABASE_URL, row_factory=dict_row))
        return conn

    conn = sqlite3.connect(sqlite_path, timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.create_function("norm_txt", 1, normalizar)
    return conn


def preparar_funcoes(conn) -> None:
    """Cria no PostgreSQL a função norm_txt (no SQLite ela é registrada em ``conectar``)."""
    if USA_POSTGRES:
        conn._conn.execute(_SQL_NORM_TXT)
        conn.commit()
