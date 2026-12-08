import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
import tracemalloc

from filtro_bloom import FiltroBloom


def ler_identificadores(caminho):
    with caminho.open(encoding="utf-8") as arquivo:
        for linha in arquivo:
            yield linha.rstrip("\n")


def carregar_historico(conexao, filtro, caminho, capacidade):
    conexao.execute(
        "CREATE TABLE historico (identificador TEXT PRIMARY KEY) WITHOUT ROWID"
    )
    quantidade = 0
    with conexao, closing(conexao.cursor()) as cursor:
        for identificador in ler_identificadores(caminho):
            cursor.execute(
                "INSERT OR IGNORE INTO historico VALUES (?)", (identificador,)
            )
            if cursor.rowcount == 0:
                continue
            if quantidade == capacidade:
                raise ValueError("O histórico excede a capacidade configurada.")
            filtro.adicionar(identificador)
            quantidade += 1
    return quantidade


def consultar(conexao, filtro, consultas):
    total = verificacoes = confirmados = 0
    with closing(conexao.cursor()) as cursor:
        for identificador in consultas:
            total += 1
            if filtro.possivelmente_contem(identificador):
                classificacao = "POSSIVELMENTE_CONHECIDO"
                presente = cursor.execute(
                    "SELECT 1 FROM historico WHERE identificador = ?", (identificador,)
                ).fetchone() is not None
                verificacoes += 1
                confirmados += int(presente)
                resultado = "ENCONTRADO" if presente else "NÃO_ENCONTRADO"
            else:
                classificacao = "DEFINITIVAMENTE_DESCONHECIDO"
                resultado = "DISPENSADA"

            print(
                f"{identificador}\n"
                f"Classificação: {classificacao}\n"
                f"Verificação definitiva: {resultado}\n"
            )

    falsos_positivos = verificacoes - confirmados
    ausentes = total - confirmados
    return {
        "consultas_processadas": total,
        "verificacoes_definitivas": verificacoes,
        "consultas_ao_sqlite_evitadas": total - verificacoes,
        "identificadores_confirmados": confirmados,
        "falsos_positivos": falsos_positivos,
        "taxa_falsos_positivos_observada": falsos_positivos / ausentes if ausentes else None,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Consulta um histórico com Filtro de Bloom."
    )
    parser.add_argument(
        "--historico", type=Path, required=True,
        help="Arquivo UTF-8 com um ID por linha.",
    )
    parser.add_argument(
        "--capacidade", type=int, required=True,
        help="Quantidade esperada de IDs únicos.",
    )
    parser.add_argument(
        "--taxa", type=float, required=True,
        help="Taxa desejada em decimal, por exemplo 0.01.",
    )
    modo = parser.add_mutually_exclusive_group(required=True)
    modo.add_argument("--id", help="Identificador para consulta individual.")
    modo.add_argument("--consultas", type=Path, help="Arquivo UTF-8 com um ID por linha.")
    args = parser.parse_args()

    tracemalloc.start()
    try:
        inicio = perf_counter()
        filtro = FiltroBloom(args.capacidade, args.taxa)
        with TemporaryDirectory(prefix="sentinela-") as pasta:
            banco = Path(pasta) / "historico.sqlite3"
            with closing(sqlite3.connect(banco)) as conexao:
                quantidade = carregar_historico(
                    conexao, filtro, args.historico, args.capacidade
                )
                inicio_consultas = perf_counter()
                consultas = ler_identificadores(args.consultas) if args.consultas else (args.id,)
                relatorio = consultar(conexao, filtro, consultas)
                sys.stdout.flush()
                tempo_consultas = perf_counter() - inicio_consultas
                tamanho_banco = banco.stat().st_size

        _, pico_python = tracemalloc.get_traced_memory()
        relatorio.update({
            "registros_historicos": quantidade,
            "capacidade_configurada": args.capacidade,
            "taxa_falsos_positivos_desejada": args.taxa,
            "posicoes_por_identificador": filtro.posicoes_por_id,
            "tamanho_filtro_bytes": filtro.quantidade_bits // 8,
            "tamanho_banco_bytes": tamanho_banco,
            "pico_alocacoes_python_bytes": pico_python,
            "tempo_carga_segundos": inicio_consultas - inicio,
            "tempo_consultas_segundos": tempo_consultas,
            "consultas_por_segundo": relatorio["consultas_processadas"] / tempo_consultas,
        })
        print(json.dumps(relatorio, indent=2, ensure_ascii=False), file=sys.stderr)
    except (OSError, ValueError, sqlite3.Error) as erro:
        parser.exit(1, f"Erro: {erro}\n")
    finally:
        tracemalloc.stop()


if __name__ == "__main__":
    main()
