"""Persistência simples em arquivo JSON, para os dados sobreviverem ao fechar o programa."""

import json
import os

from .modelos import Emprestimo, Livro, Usuario
from .servico import Biblioteca


def salvar(biblioteca: Biblioteca, caminho: str) -> None:
    """Grava todo o estado da biblioteca em JSON (escrita atômica)."""
    dados = {
        "livros": [l.para_dict() for l in biblioteca.livros.values()],
        "usuarios": [u.para_dict() for u in biblioteca.usuarios.values()],
        "emprestimos": [e.para_dict() for e in biblioteca.emprestimos],
    }
    temp = caminho + ".tmp"
    with open(temp, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    os.replace(temp, caminho)


def carregar(caminho: str) -> Biblioteca:
    """Lê o JSON; se o arquivo não existir (ou estiver corrompido), começa vazio."""
    bib = Biblioteca()
    if not os.path.exists(caminho):
        return bib
    try:
        with open(caminho, encoding="utf-8") as f:
            dados = json.load(f)
        for d in dados.get("livros", []):
            livro = Livro(**d)
            bib.livros[livro.codigo] = livro
        for d in dados.get("usuarios", []):
            usuario = Usuario(**d)
            bib.usuarios[usuario.codigo] = usuario
        bib.emprestimos = [Emprestimo(**d) for d in dados.get("emprestimos", [])]
    except (json.JSONDecodeError, TypeError, KeyError, ValueError):
        print("Aviso: arquivo de dados inválido; iniciando com a base vazia.")
        return Biblioteca()
    # Próximos códigos continuam a partir do maior já usado.
    bib._prox_livro = max(bib.livros, default=0) + 1
    bib._prox_usuario = max(bib.usuarios, default=0) + 1
    return bib
