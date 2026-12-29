"""Teste de bloqueio de introspecção do gateway GraphQL.

Uso (com o docker compose no ar):
    python tests/teste_introspeccao.py [URL]

URL padrão: http://localhost:8000/graphql
"""
import sys

import httpx

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/graphql"
HEADERS = {"X-Client-Id": "teste-introspeccao"}

CASOS = [
    ("__schema (mapa completo do esquema)", "{ __schema { types { name } } }", True),
    ("__type (detalhe de um tipo)", '{ __type(name: "UsuarioType") { name fields { name } } }', True),
    ("__typename (uso legítimo pelos clientes)", "{ __typename }", False),
]


def main():
    falhou = False
    for nome, query, deve_bloquear in CASOS:
        r = httpx.post(URL, json={"query": query}, headers=HEADERS, timeout=10)
        corpo = r.json()
        erros = corpo.get("errors") or []
        bloqueado = corpo.get("data") is None and any("introspection" in e.get("message", "") for e in erros)
        ok = bloqueado == deve_bloquear
        falhou |= not ok
        status = "OK " if ok else "ERRO"
        esperado = "bloqueado" if deve_bloquear else "permitido"
        obtido = "bloqueado" if bloqueado else "permitido"
        print(f"[{status}] {nome}: HTTP {r.status_code}, esperado {esperado}, obtido {obtido}")
        if erros:
            print(f"       mensagem: {erros[0].get('message')}")
    sys.exit(1 if falhou else 0)


if __name__ == "__main__":
    main()
