"""SQLDatabase local mínima: sustituto de ``langchain_community.utilities.SQLDatabase``.

Origen
------
Es el módulo auxiliar ``sql_db.py`` del repositorio oficial del curso
(``langchain-ai/lca-langchainV1-essentials``, carpeta ``python/``, licencia MIT,
© 2026 LangChain, Inc.). Los notebooks lo importan con::

    from sql_db import SQLDatabase

Aquí se conserva **la misma lógica** y solo se han traducido al español los
comentarios y las *docstrings*.

Por qué existe
--------------
``langchain-community`` está en proceso de retirada (incluso importarlo lanza ya
un ``DeprecationWarning``; ver
https://github.com/langchain-ai/langchain-community/issues/674). Este módulo
evita esa dependencia usando solo SQLAlchemy, que es lo que la clase original
envuelve por debajo. Implementa únicamente lo que usa el curso:
``from_uri``, ``run``, ``get_usable_table_names``, ``get_table_info`` y ``dialect``.

Uso
---
    from sql_db import SQLDatabase

    db = SQLDatabase.from_uri("sqlite:///resources/Chinook.db")
    print(db.run("SELECT COUNT(*) FROM Album"))   # -> [(347,)]

Dónde colocarlo: en la **raíz del curso** (junto a ``requirements.txt``). Los
fragmentos de la guía, ejecutados desde esa carpeta, lo encuentran solos; el
ejemplo final añade la raíz del curso a ``sys.path``.
"""

from __future__ import annotations

from sqlalchemy import MetaData, create_engine, select, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import ProgrammingError
from sqlalchemy.schema import CreateTable
from sqlalchemy.sql.sqltypes import NullType


class SQLDatabase:
    """Envoltorio mínimo sobre un motor de SQLAlchemy para que lo use un agente.

    Attributes:
        dialect: Nombre del dialecto SQL (por ejemplo ``"sqlite"``).
    """

    def __init__(
        self,
        engine: Engine,
        sample_rows_in_table_info: int = 3,
        max_string_length: int = 300,
    ):
        """Crea el envoltorio y refleja (lee) el esquema de la base de datos.

        Args:
            engine: Motor de SQLAlchemy ya creado.
            sample_rows_in_table_info: Filas de ejemplo que se muestran por tabla
                en ``get_table_info``.
            max_string_length: Longitud máxima de las cadenas devueltas por
                ``run``; las más largas se recortan con ``...``.
        """
        self._engine = engine
        self._sample_rows_in_table_info = sample_rows_in_table_info
        self._max_string_length = max_string_length
        self._metadata = MetaData()
        # Lee del motor todas las tablas existentes (nombres, columnas, tipos).
        self._metadata.reflect(bind=self._engine)

    @classmethod
    def from_uri(cls, database_uri: str, **kwargs) -> "SQLDatabase":
        """Crea la base de datos a partir de una URI de SQLAlchemy.

        Args:
            database_uri: Por ejemplo ``"sqlite:///resources/Chinook.db"``.
            **kwargs: Se pasan al constructor (``sample_rows_in_table_info``…).

        Returns:
            La instancia lista para usar.
        """
        return cls(create_engine(database_uri), **kwargs)

    @property
    def dialect(self) -> str:
        """Nombre del dialecto del motor (``"sqlite"``, ``"postgresql"``…)."""
        return self._engine.dialect.name

    def get_usable_table_names(self):
        """Devuelve los nombres de las tablas, ordenados alfabéticamente."""
        return sorted(t.name for t in self._metadata.sorted_tables)

    def _get_sample_rows(self, table) -> str:
        """Devuelve unas filas de ejemplo de una tabla, en texto tabulado.

        Args:
            table: Tabla de SQLAlchemy (de ``self._metadata``).

        Returns:
            Texto con la cabecera de columnas y las filas de ejemplo.
        """
        command = select(table).limit(self._sample_rows_in_table_info)
        columns_str = "\t".join(col.name for col in table.columns)
        try:
            with self._engine.connect() as conn:
                rows = [[str(v)[:100] for v in row] for row in conn.execute(command)]
            sample_rows_str = "\n".join("\t".join(row) for row in rows)
        except ProgrammingError:
            sample_rows_str = ""
        return (
            f"{self._sample_rows_in_table_info} rows from {table.name} table:\n"
            f"{columns_str}\n"
            f"{sample_rows_str}"
        )

    def get_table_info(self, table_names=None) -> str:
        """Devuelve el ``CREATE TABLE`` y filas de ejemplo de las tablas pedidas.

        Args:
            table_names: Lista de tablas a describir; ``None`` describe todas.

        Returns:
            Texto con el esquema de cada tabla (ordenado por nombre).
        """
        meta_tables = [
            tbl
            for tbl in self._metadata.sorted_tables
            if (table_names is None or tbl.name in table_names)
            and not (self.dialect == "sqlite" and tbl.name.startswith("sqlite_"))
        ]
        tables = []
        for table in meta_tables:
            # Se descartan las columnas de tipo desconocido (NullType), que no se
            # pueden compilar dentro del CREATE TABLE.
            for col in list(table.columns):
                if type(col.type) is NullType:
                    table._columns.remove(col)
            create_table = str(CreateTable(table).compile(self._engine)).rstrip()
            sample_rows = self._get_sample_rows(table)
            tables.append(f"{create_table}\n\n/*\n{sample_rows}\n*/")
        tables.sort()
        return "\n\n".join(tables)

    def run(self, command: str, fetch: str = "all") -> str:
        """Ejecuta una sentencia SQL y devuelve el resultado como texto.

        Args:
            command: Sentencia SQL a ejecutar.
            fetch: ``"all"`` devuelve todas las filas y ``"one"`` solo la primera.

        Returns:
            Representación en texto de la lista de tuplas resultante, o una
            cadena vacía si la sentencia no devuelve filas.

        Raises:
            sqlalchemy.exc.SQLAlchemyError: Si el SQL es inválido (las
                herramientas del curso capturan el error y lo devuelven al
                modelo como ``"Error: …"``).
        """
        # ``begin()`` abre una transacción que se confirma al salir del bloque.
        with self._engine.begin() as conn:
            cursor = conn.execute(text(command))
            if not cursor.returns_rows:
                return ""
            rows = cursor.fetchone() if fetch == "one" else cursor.fetchall()
            rows = [rows] if fetch == "one" and rows is not None else (rows or [])

        def trunc(v):
            """Recorta las cadenas demasiado largas para no saturar al modelo."""
            if isinstance(v, str) and len(v) > self._max_string_length:
                return v[: self._max_string_length - 3] + "..."
            return v

        result = [tuple(trunc(v) for v in row) for row in rows]
        return str(result) if result else ""
