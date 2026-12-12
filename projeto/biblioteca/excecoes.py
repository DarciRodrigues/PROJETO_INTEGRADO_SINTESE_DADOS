"""Exceções específicas do sistema de biblioteca.

Usar exceções próprias deixa o tratamento de erros mais claro: o menu
captura apenas BibliotecaError e mostra a mensagem ao usuário.
"""


class BibliotecaError(Exception):
    """Classe-base de todos os erros do domínio da biblioteca."""


class DadoInvalidoError(BibliotecaError):
    """Dado informado pelo usuário é inválido (vazio, negativo, etc.)."""


class LivroNaoEncontradoError(BibliotecaError):
    """Nenhum livro com o código informado existe no acervo."""


class UsuarioNaoEncontradoError(BibliotecaError):
    """Nenhum usuário com o código informado está cadastrado."""


class UsuarioDuplicadoError(BibliotecaError):
    """Já existe usuário com o mesmo número de identificação."""


class LivroIndisponivelError(BibliotecaError):
    """Todas as cópias do livro já estão emprestadas."""


class EmprestimoDuplicadoError(BibliotecaError):
    """O usuário já possui um empréstimo ativo deste mesmo livro."""


class EmprestimoNaoEncontradoError(BibliotecaError):
    """Não há empréstimo ativo do livro para o usuário informado."""
