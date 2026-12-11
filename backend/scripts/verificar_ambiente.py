"""Pré-voo: confere o ambiente antes de subir o sistema ou gravar a demonstração.

Uso (pasta backend):
    python -m scripts.verificar_ambiente               # variáveis, embeddings, índice e banco
    python -m scripts.verificar_ambiente --provedores  # + uma chamada curta a cada modelo
    python -m scripts.verificar_ambiente --rapido      # só variáveis e bibliotecas

Sai com código 1 se houver algum erro. Nunca imprime o valor de uma chave.
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import config  # noqa: E402
from app.diagnostico import AVISO, ERRO, OK, Achado, diagnosticar  # noqa: E402

SIMBOLO = {OK: "[ OK ]", AVISO: "[AVISO]", ERRO: "[ERRO]"}


def testar_provedores() -> list[Achado]:
    from app.llm.factory import obter_provedor

    gerador = config.LLM_PROVEDOR
    revisor = config.LLM_PROVEDOR_CORRECAO or gerador
    alvos = [("Chamada (geração)", gerador, None),
             ("Chamada (revisão)", revisor, config.LLM_MODELO_CORRECAO or None)]
    achados = []
    for rotulo, nome, modelo in alvos:
        if nome == "echo":
            continue
        try:
            r = obter_provedor(nome, modelo=modelo).completar(
                "Responda apenas: OK", "teste", formato_json=False
            )
            achados.append(Achado(OK, rotulo, f"{nome} · {r.modelo} respondeu"))
        except Exception as erro:  # noqa: BLE001
            achados.append(Achado(ERRO, rotulo, f"{nome}: {str(erro)[:300]}"))
    return achados


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--provedores", action="store_true", help="faz uma chamada curta a cada modelo")
    ap.add_argument("--rapido", action="store_true", help="não carrega embeddings, índice nem banco")
    args = ap.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(levelname)-8s %(message)s")

    print(f"Assistente de DFD {config.APP_VERSAO} — verificação do ambiente")
    if not args.rapido:
        print("(carregando o gerador de embeddings; com o BGE-M3 leva alguns segundos)")
    achados = diagnosticar(completo=not args.rapido)
    if args.provedores:
        achados += testar_provedores()

    largura = max(len(a.item) for a in achados)
    for a in achados:
        print(f"{SIMBOLO[a.nivel]} {a.item:<{largura}}  {a.mensagem}")
    erros = sum(a.nivel == ERRO for a in achados)
    avisos = sum(a.nivel == AVISO for a in achados)
    print(f"\nResultado: {erros} erro(s), {avisos} aviso(s).")
    return 1 if erros else 0


if __name__ == "__main__":
    raise SystemExit(main())
