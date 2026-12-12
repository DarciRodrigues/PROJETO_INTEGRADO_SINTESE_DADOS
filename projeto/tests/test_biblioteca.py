"""Testes automatizados (unittest) das regras do sistema."""

import os
import tempfile
import unittest

from biblioteca.excecoes import (
    DadoInvalidoError,
    EmprestimoDuplicadoError,
    EmprestimoNaoEncontradoError,
    LivroIndisponivelError,
    LivroNaoEncontradoError,
    UsuarioDuplicadoError,
    UsuarioNaoEncontradoError,
)
from biblioteca.persistencia import carregar, salvar
from biblioteca.relatorios import (
    relatorio_livros_disponiveis,
    relatorio_livros_emprestados,
    relatorio_usuarios,
)
from biblioteca.servico import Biblioteca


class TestBiblioteca(unittest.TestCase):
    def setUp(self):
        self.bib = Biblioteca()
        self.livro = self.bib.cadastrar_livro("Dom Casmurro", "Machado de Assis", 1899, 2)
        self.user = self.bib.cadastrar_usuario("Ana", "123", "ana@email.com")

    # --- cadastros
    def test_cadastro_livro(self):
        self.assertEqual(self.livro.copias_disponiveis, 2)
        self.assertEqual(self.livro.codigo, 1)

    def test_livro_invalido(self):
        with self.assertRaises(DadoInvalidoError):
            self.bib.cadastrar_livro("", "Autor", 2000, 1)
        with self.assertRaises(DadoInvalidoError):
            self.bib.cadastrar_livro("T", "A", 2000, 0)
        with self.assertRaises(DadoInvalidoError):
            self.bib.cadastrar_livro("T", "A", 3000, 1)

    def test_usuario_invalido_e_duplicado(self):
        with self.assertRaises(DadoInvalidoError):
            self.bib.cadastrar_usuario("", "9", "x")
        with self.assertRaises(UsuarioDuplicadoError):
            self.bib.cadastrar_usuario("Outra", "123", "y")

    # --- empréstimo / devolução
    def test_emprestimo_atualiza_copias(self):
        self.bib.emprestar(1, 1)
        self.assertEqual(self.livro.copias_disponiveis, 1)

    def test_livro_indisponivel(self):
        u2 = self.bib.cadastrar_usuario("Bia", "456", "b@email.com")
        u3 = self.bib.cadastrar_usuario("Caio", "789", "c@email.com")
        self.bib.emprestar(1, self.user.codigo)
        self.bib.emprestar(1, u2.codigo)
        with self.assertRaises(LivroIndisponivelError):
            self.bib.emprestar(1, u3.codigo)

    def test_emprestimo_duplicado(self):
        self.bib.emprestar(1, 1)
        with self.assertRaises(EmprestimoDuplicadoError):
            self.bib.emprestar(1, 1)

    def test_emprestimo_inexistentes(self):
        with self.assertRaises(LivroNaoEncontradoError):
            self.bib.emprestar(99, 1)
        with self.assertRaises(UsuarioNaoEncontradoError):
            self.bib.emprestar(1, 99)

    def test_devolucao(self):
        self.bib.emprestar(1, 1)
        self.bib.devolver(1, 1)
        self.assertEqual(self.livro.copias_disponiveis, 2)
        self.assertEqual(len(self.bib.emprestimos_ativos()), 0)

    def test_devolucao_sem_emprestimo(self):
        with self.assertRaises(EmprestimoNaoEncontradoError):
            self.bib.devolver(1, 1)

    def test_nao_devolve_duas_vezes(self):
        self.bib.emprestar(1, 1)
        self.bib.devolver(1, 1)
        with self.assertRaises(EmprestimoNaoEncontradoError):
            self.bib.devolver(1, 1)
        self.assertEqual(self.livro.copias_disponiveis, 2)

    # --- consulta
    def test_consultas(self):
        self.assertEqual(len(self.bib.consultar("titulo", "casmurro")), 1)
        self.assertEqual(len(self.bib.consultar("autor", "machado")), 1)
        self.assertEqual(len(self.bib.consultar("ano", "1899")), 1)

    def test_consulta_sem_resultado_ou_invalida(self):
        with self.assertRaises(LivroNaoEncontradoError):
            self.bib.consultar("titulo", "inexistente")
        with self.assertRaises(DadoInvalidoError):
            self.bib.consultar("ano", "abc")
        with self.assertRaises(DadoInvalidoError):
            self.bib.consultar("titulo", "  ")
        with self.assertRaises(DadoInvalidoError):
            self.bib.consultar("editora", "x")

    # --- relatórios
    def test_relatorios(self):
        self.bib.emprestar(1, 1)
        self.assertIn("Dom Casmurro", relatorio_livros_disponiveis(self.bib))
        self.assertIn("Ana", relatorio_livros_emprestados(self.bib))
        self.assertIn("ana@email.com", relatorio_usuarios(self.bib))

    def test_relatorio_vazio(self):
        self.assertEqual(relatorio_livros_emprestados(self.bib), "(nenhum registro)")

    # --- persistência
    def test_persistencia(self):
        self.bib.emprestar(1, 1)
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "dados.json")
            salvar(self.bib, caminho)
            nova = carregar(caminho)
        self.assertEqual(nova.obter_livro(1).copias_disponiveis, 1)
        self.assertEqual(len(nova.emprestimos_ativos()), 1)
        novo = nova.cadastrar_livro("Outro", "Autor", 2000, 1)
        self.assertEqual(novo.codigo, 2)

    def test_arquivo_corrompido(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "dados.json")
            with open(caminho, "w") as f:
                f.write("{ não é json")
            bib = carregar(caminho)
        self.assertEqual(len(bib.livros), 0)


if __name__ == "__main__":
    unittest.main()
