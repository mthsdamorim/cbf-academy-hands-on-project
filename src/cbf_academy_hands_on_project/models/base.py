"""
Módulo que representa um modelo de dados base.
"""

import json
import re
from datetime import date, datetime
from typing import Any, Dict, Optional, get_args, get_origin
from uuid import UUID

from pydantic import BaseModel, ValidationError


class Base(BaseModel):
    """
    Modelo de dados base
    """

    def _compose_key(
        self,
        field_name: str,
        key_prefix: Optional[str] = None,
        key_suffix: Optional[str] = None,
        key_separator: str = "_",
    ) -> str:
        """Método que compõe a chave do dicionário retornado.

        Args:
            field_name: Nome do campo do modelo.
            key_prefix: Prefixo opcional para a chave.
            key_suffix: Sufixo opcional para a chave.
            key_separator: Separador opcional para a chave.

        Returns:
            str: Chave composta.
        """
        key = ""
        if key_prefix:
            key += f"{key_prefix}{key_separator}"
        key += field_name
        if key_suffix:
            key += f"{key_separator}{key_suffix}"
        return key

    def serialize(
        self,
        key_prefix: Optional[str] = None,
        key_suffix: Optional[str] = None,
        key_separator: str = "_",
        convert_bool_to_int: bool = False,
    ) -> Dict[str, Any]:
        """Método que serializa o modelo.

        Args:
            key_prefix: Prefixo opcional para as chaves do dicionário retornado.
            key_suffix: Sufixo opcional para a chave.
            key_separator: Separador opcional para a chave.
            convert_bool_to_int: Se True, converte valores booleanos para inteiros.

        Returns:
            Dict[str, Any]: Dicionário com os campos serializados.

        Raises:
            AttributeError: Se algum campo não puder ser acessado.
        """
        try:
            result = {}

            # Itera sobre os campos do modelo Pydantic
            for field_name in self.__class__.model_fields.keys():

                # Campos privados não são serializados
                if field_name.startswith("_"):
                    continue

                field_value = getattr(self, field_name)
                key = self._compose_key(
                    field_name, key_prefix, key_suffix, key_separator
                )

                # Verifica se o valor é um modelo Base (recursivo)
                if isinstance(field_value, Base):

                    serialized_value = field_value.serialize(
                        key_prefix, key_suffix, key_separator, convert_bool_to_int
                    )

                    for s_key, s_value in serialized_value.items():
                        if convert_bool_to_int and isinstance(s_value, bool):
                            s_value = int(s_value)
                        result[f"{key}_{s_key}"] = s_value

                else:
                    value = field_value
                    if convert_bool_to_int and isinstance(value, bool):
                        value = int(value)
                    result[key] = value

            return result

        except AttributeError as e:
            raise AttributeError(
                f"Erro ao serializar {self.__class__.__name__}: {str(e)}"
            ) from e

    def serialize_all(
        self,
        key_prefix: Optional[str] = None,
        key_suffix: Optional[str] = None,
        key_separator: str = "_",
        convert_bool_to_int: bool = False,
        additional_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Método que serializa o modelo incluindo todos os campos de submodelos.

        Diferente do serialize(), este método inclui TODOS os campos possíveis
        de TODOS os submodelos que herdam de Base, mesmo quando esses campos
        estão None. Isso é útil para criar schemas fixos para bancos de dados.

        Args:
            key_prefix: Prefixo opcional para as chaves do dicionário retornado.
            key_suffix: Sufixo opcional para a chave.
            key_separator: Separador opcional para a chave.
            convert_bool_to_int: Se True, converte valores booleanos para inteiros.

        Returns:
            Dict[str, Any]: Dicionário com todos os campos serializados.

        Raises:
            AttributeError: Se algum campo não puder ser acessado.
        """
        try:
            result = additional_data.copy() if additional_data else {}

            # Itera sobre os campos do modelo Pydantic
            for field_name, field_info in self.__class__.model_fields.items():

                # Campos privados não são serializados
                if field_name.startswith("_"):
                    continue

                field_value = getattr(self, field_name)
                key = self._compose_key(
                    field_name, key_prefix, key_suffix, key_separator
                )

                # Verifica se o valor é um modelo Base (recursivo)
                if isinstance(field_value, Base):

                    serialized_value = field_value.serialize_all(
                        key_prefix, key_suffix, key_separator, convert_bool_to_int
                    )

                    for s_key, s_value in serialized_value.items():
                        if convert_bool_to_int and isinstance(s_value, bool):
                            s_value = int(s_value)
                        result[f"{key}_{s_key}"] = s_value

                # Se o valor é None, verifica se o tipo esperado é um modelo Base
                elif field_value is None:
                    # Obtém o tipo da anotação do campo
                    field_type = field_info.annotation

                    # Verifica se é Optional[SomeType] (Union[SomeType, None])
                    origin = get_origin(field_type)
                    if origin is not None:
                        args = get_args(field_type)
                        # Filtra None dos argumentos para obter o tipo real
                        actual_types = [arg for arg in args if arg is not type(None)]

                        if actual_types:
                            actual_type = actual_types[0]

                            # Verifica se o tipo é uma subclasse de Base
                            try:
                                if isinstance(actual_type, type) and issubclass(
                                    actual_type, Base
                                ):

                                    # Cria uma instância vazia do modelo usando model_construct
                                    # que não executa validação, permitindo campos obrigatórios vazios

                                    try:
                                        # Cria dicionário com todos os campos como None
                                        empty_data = {
                                            field_name: None
                                            for field_name in actual_type.model_fields.keys()
                                        }
                                        empty_instance = actual_type.model_construct(
                                            **empty_data
                                        )

                                        serialized_value = empty_instance.serialize_all(
                                            key_prefix,
                                            key_suffix,
                                            key_separator,
                                            convert_bool_to_int,
                                        )

                                        for s_key, s_value in serialized_value.items():
                                            if convert_bool_to_int and isinstance(
                                                s_value, bool
                                            ):
                                                s_value = int(s_value)
                                            result[f"{key}_{s_key}"] = s_value
                                    except (
                                        ValidationError,
                                        TypeError,
                                        AttributeError,
                                        ValueError,
                                    ):
                                        # Se mesmo com model_construct falhar, adiciona None
                                        result[key] = None
                                else:
                                    # Não é um modelo Base, adiciona None
                                    result[key] = None
                            except (TypeError, AttributeError):
                                # Se não for possível verificar issubclass, adiciona None
                                result[key] = None
                    else:
                        # Não é Optional, apenas adiciona None
                        result[key] = None

                else:
                    # Valor não-None e não-Base
                    value = field_value
                    if convert_bool_to_int and isinstance(value, bool):
                        value = int(value)
                    # Converte tipos complexos (list, dict) para JSON
                    elif isinstance(value, (list, dict)):
                        value = json.dumps(value, default=str)
                    result[key] = value

            if hasattr(self.__class__, "model_computed_fields"):

                for computed_field in self.__class__.model_computed_fields:

                    if computed_field.startswith("_"):
                        continue

                    try:
                        field_value = getattr(self, computed_field)

                        key = self._compose_key(computed_field)

                        value = field_value
                        if convert_bool_to_int and isinstance(value, bool):
                            value = int(value)
                        result[key] = value

                    except (TypeError, AttributeError):

                        key = self._compose_key(computed_field)
                        result[key] = None

            return result

        except AttributeError as e:
            raise AttributeError(
                f"Erro ao serializar {self.__class__.__name__}: {str(e)}"
            ) from e

    @classmethod
    def _python_type_to_sql(cls, python_type: type, value: Any = None) -> str:
        """Mapeia tipos Python para tipos SQL.

        Args:
            python_type: Tipo Python a ser mapeado.
            value: Valor opcional para inferir tipo quando python_type não é específico.

        Returns:
            str: Tipo SQL correspondente.
        """
        # Mapeamento direto de tipos
        type_mapping = {
            int: "INTEGER",
            float: "REAL",
            str: "TEXT",
            bool: "INTEGER",  # SQLite usa INTEGER para booleanos
            datetime: "TIMESTAMP",
            date: "DATE",
            UUID: "TEXT",  # UUID armazenado como TEXT
        }

        # Tenta mapear o tipo diretamente
        if python_type in type_mapping:
            return type_mapping[python_type]

        # Se for None, tenta inferir do valor
        if value is not None:
            value_type = type(value)
            if value_type in type_mapping:
                return type_mapping[value_type]

        # Tipos complexos vão para TEXT
        return "TEXT"

    @classmethod
    def get_sql_schema(
        cls,
        table_name: Optional[str] = None,
        primary_key: Optional[str] = "id",
        convert_bool_to_int: bool = True,
        aditional_fields: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Gera o schema SQL baseado nos campos do modelo.

        Esta função analisa todos os campos do modelo (incluindo submodelos expandidos)
        e gera o schema SQL correspondente.

        Args:
            table_name: Nome da tabela. Se None, usa o nome da classe em snake_case.
            primary_key: Nome do campo que será a chave primária. Se None, não define PK.
            convert_bool_to_int: Se True, converte booleanos para INTEGER.
            aditional_fields: Campos adicionais para serem incluídos no schema. Devem ter o nome do campo e o tipo SQL.
                Exemplo:
                {
                    "match_id": "INTEGER",
                    "event_id": "INTEGER",
                    "event_type": "TEXT",
                    "event_time": "TEXT",
                }

        Returns:
            Dict contendo:
                - 'table_name': Nome da tabela
                - 'fields': Dict com {nome_campo: tipo_sql}
                - 'ddl': String com o comando CREATE TABLE completo

        Examples:
            >>> schema = Event.get_sql_schema()
            >>> print(schema['ddl'])
            CREATE TABLE IF NOT EXISTS event (
                id TEXT PRIMARY KEY,
                type_id INTEGER,
                ...
            )
        """
        # Define o nome da tabela
        if table_name is None:
            # Converte nome da classe para snake_case

            table_name = re.sub(r"(?<!^)(?=[A-Z])", "_", cls.__name__).lower()

        # Cria uma instância vazia para analisar os campos
        try:
            # Cria dados vazios para todos os campos obrigatórios
            empty_data = {}
            for field_name, field_info in cls.model_fields.items():
                # Tenta inferir um valor default baseado no tipo
                field_type = field_info.annotation

                # Remove Optional se existir
                origin = get_origin(field_type)
                if origin is not None:
                    args = get_args(field_type)
                    actual_types = [arg for arg in args if arg is not type(None)]
                    if actual_types:
                        field_type = actual_types[0]

                # Define valores default por tipo
                if field_type == int:
                    empty_data[field_name] = 0
                elif field_type == float:
                    empty_data[field_name] = 0.0
                elif field_type == str:
                    empty_data[field_name] = ""
                elif field_type == bool:
                    empty_data[field_name] = False
                elif field_type == UUID:
                    empty_data[field_name] = UUID(
                        "00000000-0000-0000-0000-000000000000"
                    )
                elif field_type == datetime:
                    empty_data[field_name] = datetime.now()
                elif field_type == date:
                    empty_data[field_name] = date.today()
                else:
                    # Tenta criar instância vazia se for uma subclasse de Base
                    try:
                        if isinstance(field_type, type) and issubclass(
                            field_type, Base
                        ):
                            # Cria instância vazia do modelo
                            nested_empty_data = {
                                f: None for f in field_type.model_fields.keys()
                            }
                            empty_data[field_name] = field_type.model_construct(
                                **nested_empty_data
                            )
                        else:
                            empty_data[field_name] = None
                    except (TypeError, AttributeError):
                        empty_data[field_name] = None

            # Cria instância sem validação
            instance = cls.model_construct(**empty_data)

            # Serializa para obter todos os campos expandidos
            serialized = instance.serialize_all(convert_bool_to_int=convert_bool_to_int)

        except (ValidationError, TypeError, AttributeError, ValueError, KeyError):
            # Se falhar, tenta com todos os campos como None
            try:
                empty_data = {
                    field_name: None for field_name in cls.model_fields.keys()
                }
                instance = cls.model_construct(**empty_data)
                serialized = instance.serialize_all(
                    convert_bool_to_int=convert_bool_to_int
                )
            except (ValidationError, TypeError, AttributeError, ValueError, KeyError):
                # Se ainda falhar, retorna schema básico
                serialized = {}

        # Analisa os tipos dos campos
        fields_schema = {}

        for field_name, field_value in serialized.items():
            # Ignora campos privados
            if field_name.startswith("_"):
                continue

            # Infere o tipo SQL baseado no valor
            if field_value is None:
                # Tenta inferir do tipo da anotação original
                sql_type = "TEXT"
            else:
                python_type = type(field_value)
                sql_type = cls._python_type_to_sql(python_type, field_value)

            fields_schema[field_name] = sql_type

        # Adiciona campos adicionais
        if aditional_fields:

            for field_name, sql_type in aditional_fields.items():
                fields_schema[field_name] = sql_type

        # Gera o DDL
        ddl_lines = [f"CREATE TABLE IF NOT EXISTS {table_name} ("]

        field_definitions = []
        for field_name, sql_type in fields_schema.items():
            # Escapa nomes de campos com aspas duplas para evitar conflitos com palavras reservadas
            escaped_name = f'"{field_name}"'
            if field_name == primary_key:
                field_definitions.append(f"    {escaped_name} {sql_type} PRIMARY KEY")
            else:
                field_definitions.append(f"    {escaped_name} {sql_type}")

        ddl_lines.append(",\n".join(field_definitions))
        ddl_lines.append(");")

        ddl = "\n".join(ddl_lines)

        return {
            "table_name": table_name,
            "fields": fields_schema,
            "ddl": ddl,
            "field_count": len(fields_schema),
        }
