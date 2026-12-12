"""Interface de console (menu) do sistema de biblioteca."""

from .excecoes import BibliotecaError
from .persistencia import carregar, salvar
from . import relatorios

ARQUIVO_DADOS = "dados_biblioteca.json"

MENU = """
\33[0;35m ========== SISTEMA DE BIBLIOTECA ========== \33[m 
1 - Cadastrar livro
2 - Cadastrar usuário
3 - Emprestar livro
4 - Devolver livro
5 - Consultar livros
6 - Relatórios
0 - Sair
\33[0;35m===========================================\33[m"""

MENU_RELATORIOS = """
\33[0;35m---------- RELATÓRIOS ----------\33[m
1 - Livros disponíveis
2 - Livros emprestados
3 - Usuários cadastrados
4 - Acervo completo
0 - Voltar
\33[0;35m-----------------------------\33[m"""


def ler_inteiro(mensagem: str) -> int:
    """Lê um inteiro do teclado, repetindo até o valor ser válido."""
    while True:
        valor = input(mensagem).strip()
        try:
            return int(valor)
        except ValueError:
            print("Entrada inválida: digite um número inteiro.")


def acao_cadastrar_livro(bib):
    titulo = input("Título: ")
    autor = input("Autor: ")
    ano = ler_inteiro("Ano de publicação: ")
    copias = ler_inteiro("Número de cópias: ")
    livro = bib.cadastrar_livro(titulo, autor, ano, copias)
    print(f" Livro cadastrado com o código  {livro.codigo}. ")


def acao_cadastrar_usuario(bib):
    nome = input("Nome: ")
    ident = input("Número de identificação: ")
    contato = input("Contato (telefone ou e-mail): ")
    usuario = bib.cadastrar_usuario(nome, ident, contato)
    print(f" Usuário cadastrado com o código  {usuario.codigo}.")


def acao_emprestar(bib):
    livro = ler_inteiro("Código do livro: ")
    usuario = ler_inteiro("Código do usuário: ")
    bib.emprestar(livro, usuario)
    restantes = bib.obter_livro(livro).copias_disponiveis
    print(f"Empréstimo realizado. Cópias disponíveis agora: {restantes}.")


def acao_devolver(bib):
    livro = ler_inteiro("Código do livro: ")
    usuario = ler_inteiro("Código do usuário: ")
    bib.devolver(livro, usuario)
    restantes = bib.obter_livro(livro).copias_disponiveis
    print(f"Devolução registrada. Cópias disponíveis agora: {restantes}.")


def acao_consultar(bib):
    print("Consultar por: 1-Título  2-Autor  3-Ano")
    opcao = input("Opção: ").strip()
    criterios = {"1": "titulo", "2": "autor", "3": "ano"}
    if opcao not in criterios:
        print("Opção inválida.")
        return
    termo = input("Termo de busca: ")
    resultado = bib.consultar(criterios[opcao], termo)
    linhas = [
        (l.codigo, l.titulo, l.autor, l.ano_publicacao, f"{l.copias_disponiveis}/{l.copias_total}")
        for l in resultado
    ]
    print(relatorios._tabela(("Cód", "Título", "Autor", "Ano", "Disp./Total"), linhas))


def menu_relatorios(bib):
    print(MENU_RELATORIOS)
    opcao = input("Opção: ").strip()
    acoes = {
        "1": relatorios.relatorio_livros_disponiveis,
        "2": relatorios.relatorio_livros_emprestados,
        "3": relatorios.relatorio_usuarios,
        "4": relatorios.relatorio_acervo_completo,
    }
    if opcao == "0":
        return
    if opcao in acoes:
        print(acoes[opcao](bib))
    else:
        print("Opção inválida.")


def executar(caminho: str = ARQUIVO_DADOS) -> None:
    """Laço principal: mostra o menu, executa a ação e trata erros do domínio."""
    bib = carregar(caminho)
    acoes = {
        "1": acao_cadastrar_livro,
        "2": acao_cadastrar_usuario,
        "3": acao_emprestar,
        "4": acao_devolver,
        "5": acao_consultar,
        "6": menu_relatorios,
    }
    while True:
        print(MENU)
        opcao = input("Escolha uma opção: ").strip()
        if opcao == "0":
            salvar(bib, caminho)
            print("Dados salvos. Até logo!")
            break
        acao = acoes.get(opcao)
        if acao is None:
            print("Opção inválida.")
            continue
        try:
            acao(bib)
            salvar(bib, caminho)  # grava após cada operação
        except BibliotecaError as erro:
            print(f"Erro: {erro}")
        except (KeyboardInterrupt, EOFError):
            print("\nOperação cancelada.")
            salvar(bib, caminho)
            break
