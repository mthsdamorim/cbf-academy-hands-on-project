"""
Módulo de conexão com o banco de dados SQLite
"""

import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional, Type

from cbf_academy_hands_on_project.models.base import Base


class LocalDatabase:
    """
    Classe para conexão com o banco de dados SQLite
    """

    def __init__(self, db_path: Path):
        """
        Inicializa a conexão com o banco de dados SQLite
        """
        self.db_path = db_path

        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row

        self.cursor = self.conn.cursor()

    def __del__(self):
        """
        Fecha a conexão com o banco de dados SQLite
        """
        self.close()

    def __str__(self):
        """
        Retorna a string de representação do objeto
        """
        return f"LocalDatabase(db_path={self.db_path})"

    def __repr__(self):
        """
        Retorna a representação do objeto
        """
        return self.__str__()

    def close(self):
        """
        Fecha a conexão com o banco de dados SQLite
        """
        self.conn.close()

    def commit(self):
        """
        Confirma a transação no banco de dados SQLite
        """
        self.conn.commit()

    def rollback(self):
        """
        Desfaz a transação no banco de dados SQLite
        """
        self.conn.rollback()

    def drop_table(self, table_name: str, commit: bool = True) -> None:
        """
        Remove uma tabela do banco de dados

        Args:
            table_name: Nome da tabela
            commit: Se True, faz commit automaticamente
        """
        self.execute(f"DROP TABLE IF EXISTS {table_name}")
        if commit:
            self.commit()

    def get_table_info(self, table_name: str) -> List[tuple]:
        """
        Retorna informações sobre as colunas de uma tabela

        Args:
            table_name: Nome da tabela

        Returns:
            Lista de tuplas com informações das colunas
        """
        return self.fetch_all(f"PRAGMA table_info({table_name})")

    def get_all_tables(self) -> List[str]:
        """
        Retorna lista com os nomes de todas as tabelas no banco

        Returns:
            Lista com nomes das tabelas
        """
        query = "SELECT name FROM sqlite_master WHERE type='table'"
        results = self.fetch_all(query)
        return [row[0] for row in results]

    def execute(self, query: str, params: Optional[tuple] = None) -> sqlite3.Cursor:
        """
        Executa uma query SQL personalizada

        Args:
            query: Query SQL a ser executada
            params: Parâmetros opcionais para a query

        Returns:
            Cursor do SQLite

        Examples:
            >>> db.execute("SELECT * FROM events WHERE period = ?", (1,))
        """
        if params:
            return self.cursor.execute(query, params)
        return self.cursor.execute(query)

    def fetch_all(self, query: str, params: Optional[tuple] = None) -> List[tuple]:
        """
        Executa uma query e retorna todos os resultados

        Args:
            query: Query SQL a ser executada
            params: Parâmetros opcionais para a query

        Returns:
            Lista de tuplas com os resultados
        """
        self.execute(query, params)
        return self.cursor.fetchall()

    def fetch_one(self, query: str, params: Optional[tuple] = None) -> Optional[tuple]:
        """
        Executa uma query e retorna o primeiro resultado

        Args:
            query: Query SQL a ser executada
            params: Parâmetros opcionais para a query

        Returns:
            Tupla com o resultado ou None
        """
        self.execute(query, params)
        return self.cursor.fetchone()

    def table_exists(self, table_name: str) -> bool:
        """
        Verifica se uma tabela existe no banco de dados

        Args:
            table_name: Nome da tabela

        Returns:
            True se a tabela existe, False caso contrário
        """
        query = """
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name=?
        """
        result = self.fetch_one(query, (table_name,))
        return result is not None

    def count(self, table_name: str, where: Optional[str] = None) -> int:
        """
        Conta o número de registros em uma tabela

        Args:
            table_name: Nome da tabela
            where: Cláusula WHERE opcional (sem o WHERE)

        Returns:
            Número de registros

        Examples:
            >>> db.count("events")
            >>> db.count("events", "period = 1")
        """
        query = f"SELECT COUNT(*) FROM {table_name}"
        if where:
            query += f" WHERE {where}"
        result = self.fetch_one(query)
        return result[0] if result else 0

    def create_table(self, ddl: str) -> None:
        """
        Cria uma tabela a partir de um DDL

        Args:
            ddl: Comando CREATE TABLE

        Examples:
            >>> db.create_table(schema['ddl'])
        """
        self.execute(ddl)
        self.commit()

    def create_table_from_model(
        self,
        model_class: Type[Base],
        table_name: Optional[str] = None,
        primary_key: Optional[str] = "id",
        if_exists: str = "skip",
    ) -> Dict[str, Any]:
        """
        Cria uma tabela a partir de um modelo Base

        Args:
            model_class: Classe do modelo (deve herdar de Base)
            table_name: Nome da tabela (opcional, usa o nome da classe)
            primary_key: Nome do campo de chave primária
            if_exists: O que fazer se a tabela existir ('skip', 'drop', 'error')

        Returns:
            Dict com informações do schema criado

        Raises:
            ValueError: Se if_exists for 'error' e a tabela já existir

        Examples:
            >>> db.create_table_from_model(Event, table_name="events")
        """
        # Gera o schema
        schema = model_class.get_sql_schema(
            table_name=table_name, primary_key=primary_key
        )

        table_name = schema["table_name"]

        # Verifica se a tabela existe
        if self.table_exists(table_name):
            if if_exists == "skip":
                return schema
            elif if_exists == "drop":
                self.execute(f"DROP TABLE IF EXISTS {table_name}")
                self.commit()
            elif if_exists == "error":
                raise ValueError(f"Tabela {table_name} já existe")

        # Cria a tabela
        self.create_table(schema["ddl"])

        return schema

    def insert(
        self, table_name: str, data: Dict[str, Any], commit: bool = True
    ) -> int | None:
        """
        Insere um único registro na tabela

        Args:
            table_name: Nome da tabela
            data: Dicionário com os dados a serem inseridos
            commit: Se True, faz commit automaticamente

        Returns:
            ID do último registro inserido

        Examples:
            >>> data = {'id': '123', 'name': 'Test', 'value': 42}
            >>> db.insert('my_table', data)
        """
        # Escapa nomes de campos com aspas duplas
        columns = ", ".join([f'"{col}"' for col in data.keys()])
        placeholders = ", ".join(["?" for _ in data])
        query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"

        self.cursor.execute(query, list(data.values()))

        if commit:
            self.commit()

        return self.cursor.lastrowid

    def insert_many(
        self, table_name: str, data_list: List[Dict[str, Any]], commit: bool = True
    ) -> int:
        """
        Insere múltiplos registros na tabela (bulk insert)

        Args:
            table_name: Nome da tabela
            data_list: Lista de dicionários com os dados
            commit: Se True, faz commit automaticamente

        Returns:
            Número de registros inseridos

        Examples:
            >>> data_list = [
            ...     {'id': '1', 'name': 'A', 'value': 10},
            ...     {'id': '2', 'name': 'B', 'value': 20}
            ... ]
            >>> db.insert_many('my_table', data_list)
        """
        if not data_list:
            return 0

        # Coleta TODAS as chaves de TODOS os registros
        all_keys = set()
        for data in data_list:
            all_keys.update(data.keys())

        all_keys = sorted(all_keys)  # Ordem consistente

        # Normaliza todos os dicts para terem as mesmas keys
        normalized_data = []
        for data in data_list:
            normalized = {key: data.get(key, None) for key in all_keys}
            normalized_data.append(normalized)

        # Usa as chaves normalizadas (escapadas)
        columns = ", ".join([f'"{col}"' for col in all_keys])
        placeholders = ", ".join(["?" for _ in all_keys])
        query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"

        # Prepara os valores mantendo a ordem das colunas
        values_list = [list(data.values()) for data in normalized_data]

        self.cursor.executemany(query, values_list)

        if commit:
            self.commit()

        return len(data_list)

    def insert_from_model(
        self,
        table_name: str,
        model: Base,
        use_serialize_all: bool = True,
        convert_bool_to_int: bool = True,
        commit: bool = True,
    ) -> int:
        """
        Insere um registro a partir de um modelo Base

        Args:
            table_name: Nome da tabela
            model: Instância do modelo Base
            use_serialize_all: Se True, usa serialize_all() em vez de serialize()
            convert_bool_to_int: Se True, converte booleanos para inteiros
            commit: Se True, faz commit automaticamente

        Returns:
            ID do último registro inserido

        Examples:
            >>> event = Event(**event_data)
            >>> db.insert_from_model('events', event)
        """
        if use_serialize_all:
            data = model.serialize_all(convert_bool_to_int=convert_bool_to_int)
        else:
            data = model.serialize(convert_bool_to_int=convert_bool_to_int)

        return self.insert(table_name, data, commit=commit)

    def insert_many_from_models(
        self,
        table_name: str,
        models: List[Base],
        convert_bool_to_int: bool = True,
        commit: bool = True,
        batch_size: int = 1000,
        additional_data: Optional[Dict[str, Any]] = None,
    ) -> int:
        """
        Insere múltiplos registros a partir de modelos Base (bulk insert)

        Args:
            table_name: Nome da tabela
            models: Lista de instâncias do modelo Base
            use_serialize_all: Se True, usa serialize_all() em vez de serialize()
            convert_bool_to_int: Se True, converte booleanos para inteiros
            commit: Se True, faz commit automaticamente
            batch_size: Tamanho do lote para inserção (para grandes volumes)

        Returns:
            Número total de registros inseridos

        Examples:
            >>> events = [Event(**data) for data in events_data]
            >>> db.insert_many_from_models('events', events)
        """
        if not models:
            return 0

        total_inserted = 0

        # Processa em lotes
        for i in range(0, len(models), batch_size):
            batch = models[i : i + batch_size]

            # Serializa os modelos
            data_list = [
                model.serialize_all(
                    convert_bool_to_int=convert_bool_to_int,
                    additional_data=additional_data,
                )
                for model in batch
            ]

            # Insere o lote
            inserted = self.insert_many(table_name, data_list, commit=False)
            total_inserted += inserted

        if commit:
            self.commit()

        return total_inserted
