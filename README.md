# Monitor de rede

Quando a internet cai no meio do trabalho, o primeiro passo é testar a conexão para descobrir se o problema é a rede inteira ou apenas um site. Este script organiza essa verificação: testa uma lista de hosts e registra todos os resultados.

Roda com Python 3, sem instalar nada.

```bash
python3 monitor.py
```

Ele lê os hosts do `hosts.txt`, testa um por um e exibe na tela:

```
2026-12-09 03:15:00 | 8.8.8.8 | ok | 12.4 ms
2026-12-09 03:15:02 | google.com | ok | 18.9 ms
```

O mesmo resultado é gravado no `monitor_log.csv`, com data, hora, host, status e latência. Depois, é possível abrir o arquivo no Excel ou no Google Planilhas e verificar em quais horários a rede caiu.

Outras formas de executar:

```bash
# testar apenas um host
python3 monitor.py --host 8.8.8.8

# usar outra lista e outro arquivo de saída
python3 monitor.py --hosts meus-hosts.txt --saida log-de-hoje.csv
```

## Como interpretar o log

- `ok` com latência baixa: o host está respondendo normalmente.
- `ok` com latência muito alta: o host responde, mas está lento — a rede pode estar congestionada.
- `falhou`: sem resposta dentro do tempo limite. Se falhar no 8.8.8.8 e no google.com ao mesmo tempo, o problema provavelmente é a sua internet. Se falhar apenas em um host, o problema pode ser só dele.

É possível executá-lo em intervalos regulares — por exemplo, por meio de um agendador — e depois consultar o CSV para identificar se a queda ocorreu em um horário específico. Foi para isso que criei o log: sem ele, só lembramos que "caiu ontem", sem saber quando nem por quanto tempo.

## Arquivos

- `monitor.py` — o script
- `hosts.txt` — a lista de exemplo: 8.8.8.8, 1.1.1.1 e google.com
- `monitor_log.csv` — criado na primeira execução; não vai para o GitHub

Testei no Linux. O comando `ping` precisa existir no sistema, o que já acontece na maioria das instalações.
