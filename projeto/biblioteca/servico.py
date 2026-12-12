"""Regras de negócio da biblioteca: cadastro, empréstimo, devolução e consulta."""

from datetime import date
from typing import List

from .excecoes import (
    DadoInvalidoError,
    EmprestimoDuplicadoError,
    EmprestimoNaoEncontradoError,
    LivroIndisponivelError,
    LivroNaoEncontradoError,
    UsuarioDuplicadoError,
    UsuarioNaoEncontradoError,
)
from .modelos import Emprestimo, Livro, Usuario


class Biblioteca:
    """Concentra o acervo, os usuários e os empréstimos.

    A classe não faz entrada/saída: isso fica no menu. Assim as regras
    podem ser testadas e reutilizadas (ex.: em uma futura interface web).
    """

    def __init__(self):
        self.livros: dict[int, Livro] = {}
        self.usuarios: dict[int, Usuario] = {}
        self.emprestimos: List[Emprestimo] = []
        self._prox_livro = 1
        self._prox_usuario = 1

    # ---------------------------------------------------------- cadastros
    def cadastrar_livro(self, titulo, autor, ano_publicacao, copias) -> Livro:
        """Cadastra um livro; o código é gerado automaticamente."""
        livro = Livro(self._prox_livro, titulo, autor, ano_publicacao, copias)
        self.livros[livro.codigo] = livro
        self._prox_livro += 1
        return livro

    def cadastrar_usuario(self, nome, identificacao, contato) -> Usuario:
        """Cadastra um usuário; a identificação não pode se repetir."""
        usuario = Usuario(self._prox_usuario, nome, identificacao, contato)
        if any(u.identificacao == usuario.identificacao for u in self.usuarios.values()):
            raise UsuarioDuplicadoError(
                f"Já existe usuário com a identificação '{usuario.identificacao}'."
            )
        self.usuarios[usuario.codigo] = usuario
        self._prox_usuario += 1
        return usuario

    # ------------------------------------------------------------ buscas
    def obter_livro(self, codigo: int) -> Livro:
        try:
            return self.livros[codigo]
        except KeyError:
            raise LivroNaoEncontradoError(f"Livro de código {codigo} não encontrado.")

    def obter_usuario(self, codigo: int) -> Usuario:
        try:
            return self.usuarios[codigo]
        except KeyError:
            raise UsuarioNaoEncontradoError(f"Usuário de código {codigo} não encontrado.")

    def _emprestimo_ativo(self, livro_codigo: int, usuario_codigo: int):
        for e in self.emprestimos:
            if e.ativo and e.livro_codigo == livro_codigo and e.usuario_codigo == usuario_codigo:
                return e
        return None

    # -------------------------------------------------------- empréstimo
    def emprestar(self, livro_codigo: int, usuario_codigo: int) -> Emprestimo:
        """Empresta um livro, verificando antes a disponibilidade."""
        livro = self.obter_livro(livro_codigo)
        self.obter_usuario(usuario_codigo)  # garante que o usuário existe
        if self._emprestimo_ativo(livro_codigo, usuario_codigo):
            raise EmprestimoDuplicadoError("Este usuário já está com um exemplar deste livro.")
        if not livro.disponivel:
            raise LivroIndisponivelError(f"Não há cópias disponíveis de '{livro.titulo}'.")
        livro.emprestar_copia()  # atualiza o estoque
        emp = Emprestimo(livro_codigo, usuario_codigo, date.today().isoformat())
        self.emprestimos.append(emp)
        return emp

    def devolver(self, livro_codigo: int, usuario_codigo: int) -> Emprestimo:
        """Registra a devolução e devolve a cópia ao estoque."""
        livro = self.obter_livro(livro_codigo)
        self.obter_usuario(usuario_codigo)
        emp = self._emprestimo_ativo(livro_codigo, usuario_codigo)
        if emp is None:
            raise EmprestimoNaoEncontradoError("Não há empréstimo ativo deste livro para este usuário.")
        emp.data_devolucao = date.today().isoformat()
        livro.devolver_copia()  # atualiza o estoque
        return emp

    # ---------------------------------------------------------- consulta
    def consultar(self, criterio: str, termo: str) -> List[Livro]:
        """Consulta livros por 'titulo', 'autor' ou 'ano'."""
        termo = (termo or "").strip()
        if not termo:
            raise DadoInvalidoError("Informe um termo para a busca.")
        if criterio == "titulo":
            res = [l for l in self.livros.values() if termo.lower() in l.titulo.lower()]
        elif criterio == "autor":
            res = [l for l in self.livros.values() if termo.lower() in l.autor.lower()]
        elif criterio == "ano":
            if not termo.isdigit():
                raise DadoInvalidoError("O ano deve ser numérico.")
            res = [l for l in self.livros.values() if l.ano_publicacao == int(termo)]
        else:
            raise DadoInvalidoError("Critério de busca inválido.")
        if not res:
            raise LivroNaoEncontradoError("Nenhum livro encontrado para a consulta.")
        return res

    # --------------------------------------------------------- listagens
    def livros_disponiveis(self) -> List[Livro]:
        return [l for l in self.livros.values() if l.disponivel]

    def emprestimos_ativos(self) -> List[Emprestimo]:
        return [e for e in self.emprestimos if e.ativo]
