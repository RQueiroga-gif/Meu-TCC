"""Diagnóstico da configuração efetiva (pré-voo).

Confere, antes do primeiro uso, o que faria o sistema falhar ou mudar de
comportamento em silêncio: chave de API ausente para o provedor escolhido,
gerador de embeddings que caiu no determinístico, índice vazio ou construído
por outro gerador, banco sem usuários, SECRET_KEY de exemplo.

Usado em dois pontos:
  * na subida da API (app/main.py), que registra cada achado no log;
  * em ``python -m scripts.verificar_ambiente``, que imprime a lista e, com
    ``--provedores``, faz uma chamada curta a cada modelo configurado.

Nenhuma mensagem inclui o valor de uma chave: só se ela está definida.
"""
from __future__ import annotations

import importlib.util
import logging
from dataclasses import dataclass
from pathlib import Path

from .config import RAIZ, RAIZ_PROJETO, config

log = logging.getLogger(__name__)

ERRO, AVISO, OK = "erro", "aviso", "ok"
CHAVE_DO_PROVEDOR = {"groq": "GROQ_API_KEY", "gemini": "GEMINI_API_KEY"}


@dataclass(frozen=True, slots=True)
class Achado:
    nivel: str      # erro | aviso | ok
    item: str
    mensagem: str


def _tem_modulo(nome: str) -> bool:
    try:
        return importlib.util.find_spec(nome) is not None
    except (ImportError, ValueError):
        return False


def _provedor(papel: str, nome: str, modelo: str) -> Achado:
    if nome == "echo":
        return Achado(
            AVISO, papel,
            "echo (simulador determinístico, sem modelo real): serve só para testes; "
            "para a demonstração use groq/gemini",
        )
    chave = CHAVE_DO_PROVEDOR[nome]
    if not getattr(config, chave):
        return Achado(ERRO, papel, f"{nome} escolhido, mas {chave} está vazia no .env")
    return Achado(OK, papel, f"{nome} · {modelo} · {chave} definida")


def _modelo_padrao(nome: str) -> str:
    return {"groq": config.GROQ_MODELO, "gemini": config.GEMINI_MODELO}.get(nome, "—")


def _configuracao() -> list[Achado]:
    achados: list[Achado] = []

    arquivos = [p for p in (RAIZ_PROJETO / ".env", RAIZ / ".env") if p.exists()]
    if arquivos:
        achados.append(Achado(OK, ".env", f"lido de {arquivos[0]}"))
    else:
        achados.append(Achado(
            AVISO, ".env",
            f"não encontrado em {RAIZ_PROJETO}; valem as variáveis do ambiente e os "
            "padrões (normal em contêiner). Copie .env.example para .env",
        ))

    if config.chave_insegura:
        achados.append(Achado(
            AVISO, "SECRET_KEY",
            "valor padrão/de exemplo: tokens podem ser forjados. Gere uma: "
            "python -c \"import secrets; print(secrets.token_hex(32))\"",
        ))
    else:
        achados.append(Achado(OK, "SECRET_KEY", "definida"))

    gerador = config.LLM_PROVEDOR
    achados.append(_provedor("LLM (geração)", gerador, _modelo_padrao(gerador)))
    revisor = config.LLM_PROVEDOR_CORRECAO or gerador
    modelo_revisor = config.LLM_MODELO_CORRECAO or _modelo_padrao(revisor)
    achados.append(_provedor("LLM (revisão de texto)", revisor, modelo_revisor))

    if config.ANONIMIZADOR_NER:
        if not _tem_modulo("spacy"):
            achados.append(Achado(
                AVISO, "NER (RN06)",
                "spaCy não instalado: nomes de pessoas não serão minimizados "
                "(CPF, e-mail, telefone etc. continuam)",
            ))
        elif not _tem_modulo(config.ANONIMIZADOR_MODELO_NER):
            achados.append(Achado(
                AVISO, "NER (RN06)",
                f"modelo {config.ANONIMIZADOR_MODELO_NER} não instalado: nomes de pessoas "
                "não serão minimizados",
            ))
        else:
            achados.append(Achado(OK, "NER (RN06)", f"spaCy · {config.ANONIMIZADOR_MODELO_NER}"))
    return achados


def _embeddings_e_indice() -> list[Achado]:
    import numpy as np

    from .core.embeddings import obter_embedder
    from .core.lexical import modo_efetivo

    achados: list[Achado] = []
    embedder = obter_embedder()           # carrega o modelo (o BGE-M3 leva alguns segundos)
    pedido = (config.EMBEDDING_MODELO or "hash").strip().lower()
    caiu = pedido != "hash" and embedder.identificador.startswith("hash")
    if caiu:
        achados.append(Achado(
            AVISO, "Embeddings",
            f"EMBEDDING_MODELO={config.EMBEDDING_MODELO}, mas a biblioteca não está "
            "instalada: usando o gerador determinístico (sem semântica). A configuração "
            "do TCC exige sentence-transformers (BGE-M3)",
        ))
    else:
        achados.append(Achado(
            OK, "Embeddings",
            f"{embedder.identificador} · limiar do portão {embedder.limiar:.2f}",
        ))
    achados.append(Achado(OK, "Recuperação", f"modo efetivo: {modo_efetivo()}"))

    arquivo = Path(config.INDICE_ARQUIVO)
    if not arquivo.exists():
        achados.append(Achado(
            ERRO, "Índice vetorial",
            f"não existe ({arquivo}). Rode na pasta backend: python -m scripts.seed",
        ))
        return achados
    try:
        with np.load(arquivo, allow_pickle=False) as dados:
            total = len(dados["ids"])
            construido = str(dados["gerador"]) if "gerador" in dados.files else ""
    except Exception as erro:  # noqa: BLE001
        achados.append(Achado(ERRO, "Índice vetorial", f"ilegível ({erro}); rode o seed"))
        return achados
    if total == 0:
        achados.append(Achado(ERRO, "Índice vetorial", "vazio. Rode: python -m scripts.seed"))
    elif construido and construido != embedder.identificador:
        achados.append(Achado(
            ERRO, "Índice vetorial",
            f"construído com '{construido}', mas o gerador ativo é "
            f"'{embedder.identificador}': a busca seria recusada. "
            "Rode: python -m scripts.seed --reindexar",
        ))
    else:
        achados.append(Achado(OK, "Índice vetorial", f"{total} trechos · {construido or '?'}"))
    return achados


def _banco() -> list[Achado]:
    from sqlalchemy import func, select

    from .database import saude, sessao_escopo
    from .models import Usuario

    if not saude():
        return [Achado(ERRO, "Banco", f"{config.DB_DIALETO} não responde (veja o log)")]
    try:
        with sessao_escopo() as sessao:
            usuarios = sessao.execute(select(func.count()).select_from(Usuario)).scalar_one()
    except Exception as erro:  # noqa: BLE001
        return [Achado(ERRO, "Banco", f"esquema não aplicado ({erro})")]
    if not usuarios:
        return [Achado(ERRO, "Banco", "sem usuários. Rode: python -m scripts.seed")]
    return [Achado(OK, "Banco", f"{config.DB_DIALETO} · {usuarios} usuários")]


def diagnosticar(*, completo: bool = True) -> list[Achado]:
    """Lista os achados da configuração efetiva.

    Args:
        completo: inclui embeddings, índice e banco (carrega o gerador de
            embeddings); False confere só variáveis e bibliotecas.
    """
    achados = _configuracao()
    if completo:
        achados += _embeddings_e_indice()
        achados += _banco()
    return achados


def registrar_no_log(achados: list[Achado]) -> None:
    """Escreve cada achado no log da API, em nível compatível com a gravidade."""
    for a in achados:
        nivel = {ERRO: logging.ERROR, AVISO: logging.WARNING}.get(a.nivel, logging.INFO)
        log.log(nivel, "[pré-voo] %s: %s", a.item, a.mensagem)
    erros = sum(a.nivel == ERRO for a in achados)
    if erros:
        log.error(
            "[pré-voo] %d problema(s) impedem o fluxo completo. Detalhes: "
            "python -m scripts.verificar_ambiente", erros,
        )


__all__ = ["Achado", "diagnosticar", "registrar_no_log", "ERRO", "AVISO", "OK"]
