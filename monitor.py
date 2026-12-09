"""Monitor de rede.

Testa uma lista de hosts com ping, mede a latência
e grava o resultado num CSV com data e hora.

Uso:
    python3 monitor.py
    python3 monitor.py --host 8.8.8.8
    python3 monitor.py --hosts hosts.txt --saida monitor_log.csv
"""

import argparse
import csv
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# Padrão do tempo que o ping mostra no Linux: "time=12.3 ms"
PADRAO_TEMPO = re.compile(r"time=([\d.]+)\s*ms")


def testar_host(host, timeout=2):
    """Faz um ping e devolve (respondendo, latencia_ms)."""
    try:
        resultado = subprocess.run(
            ["ping", "-c", "1", "-W", str(timeout), host],
            capture_output=True,
            text=True,
            timeout=timeout + 5,
        )
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError) as erro:
        print(f"Não consegui rodar o ping: {erro}")
        return False, None

    achado = PADRAO_TEMPO.search(resultado.stdout)
    if resultado.returncode == 0 and achado:
        return True, float(achado.group(1))
    return False, None


def ler_hosts(caminho):
    """Lê os hosts de um arquivo, uma por linha. Ignora linha vazia e #."""
    hosts = []
    for linha in Path(caminho).read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if linha and not linha.startswith("#"):
            hosts.append(linha)
    return hosts


def gravar_log(caminho, linhas):
    """Acrescenta as linhas no CSV, criando o cabeçalho se for novo."""
    novo = not Path(caminho).exists()
    with open(caminho, "a", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        if novo:
            escritor.writerow(["data_hora", "host", "status", "latencia_ms"])
        escritor.writerows(linhas)


def main():
    parser = argparse.ArgumentParser(description="Testa hosts com ping e registra o resultado.")
    parser.add_argument("--host", help="testa só um host, ex.: 8.8.8.8")
    parser.add_argument("--hosts", default="hosts.txt", help="arquivo com a lista de hosts")
    parser.add_argument("--saida", default="monitor_log.csv", help="arquivo CSV do log")
    parser.add_argument("--timeout", type=int, default=2, help="tempo máximo por ping, em segundos")
    args = parser.parse_args()

    if args.host:
        hosts = [args.host]
    else:
        try:
            hosts = ler_hosts(args.hosts)
        except FileNotFoundError:
            print(f"Não achei o arquivo {args.hosts}. Cria ele ou usa --host.")
            sys.exit(1)
        if not hosts:
            print(f"O arquivo {args.hosts} não tem nenhum host.")
            sys.exit(1)

    linhas = []
    for host in hosts:
        respondendo, latencia = testar_host(host, args.timeout)
        status = "ok" if respondendo else "falhou"
        agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        latencia_texto = f"{latencia:.1f} ms" if latencia is not None else "-"
        print(f"{agora} | {host} | {status} | {latencia_texto}")
        linhas.append([agora, host, status, latencia if latencia is not None else ""])

    gravar_log(args.saida, linhas)
    print(f"Resultado salvo em {args.saida}")


if __name__ == "__main__":
    main()
