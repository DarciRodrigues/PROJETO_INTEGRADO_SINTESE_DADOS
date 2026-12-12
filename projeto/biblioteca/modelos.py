"""Modelos de dados do sistema (programação orientada a objetos)."""

from dataclasses import dataclass, field, asdict
from datetime import date
from typing import Optional

from .excecoes import DadoInvalidoError


@dataclass
class Livro:
    """Representa um título do acervo e o controle de suas cópias."""

    codigo: int
    titulo: str
    autor: str
    ano_publicacao: int
    copias_total: int
    copias_disponiveis: int = field(default=-1)

    def __post_init__(self):
        # Valida os dados no momento da criação do objeto.
        self.titulo = (self.titulo or "").strip()
        self.autor = (self.autor or "").strip()
        if not self.titulo:
            raise DadoInvalidoError("O título do livro não pode ser vazio.")
        if not self.autor:
            raise DadoInvalidoError("O autor do livro não pode ser vazio.")
        if not isinstance(self.ano_publicacao, int) or not (0 < self.ano_publicacao <= date.today().year):
            raise DadoInvalidoError("Ano de publicação inválido.")
        if not isinstance(self.copias_total, int) or self.copias_total < 1:
            raise DadoInvalidoError("O número de cópias deve ser um inteiro maior que zero.")
        # Se não informado, todas as cópias começam disponíveis.
        if self.copias_disponiveis == -1:
            self.copias_disponiveis = self.copias_total
        if not (0 <= self.copias_disponiveis <= self.copias_total):
            raise DadoInvalidoError("Cópias disponíveis fora do intervalo permitido.")

    @property
    def disponivel(self) -> bool:
        """Indica se há ao menos uma cópia para empréstimo."""
        return self.copias_disponiveis > 0

    def emprestar_copia(self) -> None:
        """Reduz em 1 o número de cópias disponíveis."""
        self.copias_disponiveis -= 1

    def devolver_copia(self) -> None:
        """Aumenta em 1 o número de cópias disponíveis."""
        self.copias_disponiveis += 1

    def para_dict(self) -> dict:
        return asdict(self)


@dataclass
class Usuario:
    """Representa um usuário cadastrado na biblioteca."""

    codigo: int
    nome: str
    identificacao: str
    contato: str

    def __post_init__(self):
        self.nome = (self.nome or "").strip()
        self.identificacao = (self.identificacao or "").strip()
        self.contato = (self.contato or "").strip()
        if not self.nome:
            raise DadoInvalidoError("O nome do usuário não pode ser vazio.")
        if not self.identificacao:
            raise DadoInvalidoError("O número de identificação não pode ser vazio.")
        if not self.contato:
            raise DadoInvalidoError("O contato não pode ser vazio.")

    def para_dict(self) -> dict:
        return asdict(self)


@dataclass
class Emprestimo:
    """Registro de um empréstimo; data_devolucao None significa 'em aberto'."""

    livro_codigo: int
    usuario_codigo: int
    data_emprestimo: str
    data_devolucao: Optional[str] = None

    @property
    def ativo(self) -> bool:
        return self.data_devolucao is None

    def para_dict(self) -> dict:
        return asdict(self)
