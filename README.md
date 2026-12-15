# Industrial IoT · Motor telemetry lab

A local, simulated three-motor line. Docker Compose provisions MQTT, Telegraf, InfluxDB and a nine-panel Grafana dashboard. Stop the publisher to compare missing telemetry with a real zero. No PLC required.

## Monitoramento de motores industriais

```mermaid
flowchart LR
  S[3 motores simulados] -->|JSON| M[Mosquitto]
  M -->|MQTT QoS 1| T[Telegraf]
  T --> I[InfluxDB 2]
  I -->|Flux| G[Grafana]
```

O [painel](dashboards/motors.json) mostra uma linha por motor, com estado atual, corrente e temperatura. Os gráficos exibem máximos por janela para destacar picos. O estado consulta os últimos 10 segundos mesmo quando o período histórico muda. A atualização ocorre a cada 5 segundos, no fuso de São Paulo.

## Executar localmente

Instale Git, Docker com Compose v2 e Python 3. No Windows, use Python no PATH ou substitua python por py.

```sh
git clone https://github.com/DenisAutomation/industrial-iot.git
cd industrial-iot
python init.py
docker compose config --quiet
docker compose up -d
docker compose ps
```

Abra [Grafana local](http://127.0.0.1:3000/d/motor-lab) com usuário **admin** e o valor de **GRAFANA_PASSWORD** no arquivo local .env. Aguarde a inicialização do banco e a chegada das primeiras amostras. Se necessário, consulte os logs com `docker compose logs --tail 50 collector influx broker`.

## O que observar

Cada motor percorre 120 passos, aproximadamente dois minutos. Os ciclos começam defasados em 40 passos. As faixas são fictícias e a temperatura é sintética.

| Código | Estado | Passos | Corrente |
| --- | --- | ---: | ---: |
| 0 | Parado | 15 | 0 A |
| 1 | Vazio | 25 | 6–10 A |
| 2 | Em carga | 70 | 27–37 A |
| 3 | Sobrecarga simulada | 10 | 46–50 A |

1. Observe pelo menos um ciclo completo e compare as três correntes.
2. Execute `docker compose stop simulator`. Após a última amostra sair da janela de 10 s e o painel atualizar, confira a ausência de dados atuais. O histórico continua disponível.
3. Execute `docker compose start simulator`. O primeiro motor reinicia parado, com leitura válida de 0 A.
4. Encerre com `docker compose down`. Os volumes ficam preservados. Guarde o .env associado aos volumes.

## Contrato de telemetria

Tópico de exemplo: `lab/motor01/data`. O [simulador](simulate.sh) publica uma mensagem por motor a cada ciclo.

```json
{"amps":27,"mode":2,"temperature":39}
```

O [Telegraf](telegraf.conf) extrai a tag asset do tópico e registra o horário de coleta. Measurement motor, campos amps (A), mode (código) e temperature (°C), bucket telemetry, retenção de sete dias. A janela detecta ausência de coleta, sem verificar a idade de uma medição na origem.

## Validação offline

Em Linux ou WSL com Python 3.11+ e PyYAML, execute `python3 test_lab.py`. O teste substitui mosquitto_pub, verifica 360 mensagens, os estados, os campos das nove consultas e a sintaxe YAML/TOML. O teste integrado com Docker e a execução das consultas Flux ainda precisam de validação.

## Escopo

Laboratório local com dados inventados. Somente Grafana publica porta no host, limitada ao loopback. O broker admite clientes anônimos na rede do Compose. O laboratório compartilha um token administrativo entre serviços. Não exponha a pilha nem conecte equipamentos reais. Para outro ambiente, separe tokens de leitura e escrita, configure autenticação e TLS e revise as versões das imagens. Nunca publique .env.
