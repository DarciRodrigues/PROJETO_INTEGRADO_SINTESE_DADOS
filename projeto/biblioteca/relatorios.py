"""Geração de relatórios em texto (tabelas alinhadas para o console)."""

from .servico import Biblioteca


def _tabela(cabecalho, linhas) -> str:
    """Monta uma tabela de texto com colunas alinhadas."""
    if not linhas:
        return "(nenhum registro)"
    larguras = [max(len(str(c)) for c in col) for col in zip(cabecalho, *linhas)]
    fmt = " | ".join("{:<%d}" % w for w in larguras)
    sep = "-+-".join("-" * w for w in larguras)
    out = [fmt.format(*cabecalho), sep]
    out += [fmt.format(*[str(c) for c in l]) for l in linhas]
    return "\n".join(out)


def relatorio_livros_disponiveis(bib: Biblioteca) -> str:
    linhas = [
        (l.codigo, l.titulo, l.autor, l.ano_publicacao, f"{l.copias_disponiveis}/{l.copias_total}")
        for l in bib.livros_disponiveis()
    ]
    return _tabela(("\33[0;32m Cód \33[m", "\33[0;32m Título \33[m ", "\33[0;32m Autor \33[m ",
                    "\33[0;32m Ano \33[m ", "\33[0;32m Disp./Total\33[m "), linhas)


def relatorio_livros_emprestados(bib: Biblioteca) -> str:
    linhas = []
    for e in bib.emprestimos_ativos():
        livro = bib.livros[e.livro_codigo]
        usuario = bib.usuarios[e.usuario_codigo]
        linhas.append((livro.codigo, livro.titulo, usuario.nome, e.data_emprestimo))
    return _tabela(("\33[0;32m Cód livro \33[m ", "\33[0;32m Título \33[m ",
                    "\33[0;32m Usuário \33[m ", "\33[0;32m Data empréstimo \33[m "), linhas)


def relatorio_usuarios(bib: Biblioteca) -> str:
    linhas = [(u.codigo, u.nome, u.identificacao, u.contato) for u in bib.usuarios.values()]
    return _tabela(("\33[0;32m Cód \33[m ", "\33[0;32m Nome \33[m ",
                    "\33[0;32m Identificação \33[m ", "\33[0;32m Contato \33[m "), linhas)


def relatorio_acervo_completo(bib: Biblioteca) -> str:
    linhas = [
        (l.codigo, l.titulo, l.autor, l.ano_publicacao, l.copias_disponiveis, l.copias_total)
        for l in bib.livros.values()
    ]
    return _tabela(("\33[0;32m Cód \33[m ", " \33[0;32m Título \33[m ",
                    "\33[0;32m Autor \33[m ", "\33[0;32m Ano \33[m ",
                    "\33[0;32m Disp. \33[m ", "\33[0;32m Total \33[m "), linhas)
