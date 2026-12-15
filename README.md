# Industrial IoT

## MQTT telemetry · Telemetria MQTT

Simulated current reading for a demo motor. Use a new UTC timestamp for every sample.

Tópico de demonstração: `demo/line01/motor01/current`

```json
{"timestamp":"2026-01-01T12:00:00Z","value":12.5,"unit":"A","quality":"good"}
```

Para testar um consumidor, publique uma amostra por segundo em um broker de laboratório. Após cinco segundos sem atualização, indique dado desatualizado. Preserve o último valor com seu horário. Uma mensagem válida com valor zero representa uma medição real de zero no cenário simulado.

Suggested path · Fluxo sugerido  
MQTT → Node-RED → InfluxDB → Grafana
