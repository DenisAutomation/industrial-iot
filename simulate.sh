#!/bin/sh
set -eu
tick=0
while :; do
  for id in 1 2 3; do
    phase=$(((tick + (id-1)*40) % 120))
    noise=$(((tick*7 + id*3) % 5))
    if [ "$phase" -lt 15 ]; then
      mode=0; amps=0
    elif [ "$phase" -lt 40 ]; then
      mode=1; amps=$((6+noise))
    elif [ "$phase" -lt 110 ]; then
      mode=2; amps=$((24+id*3+noise))
    else
      mode=3; amps=$((46+noise))
    fi
    payload=$(printf '{"amps":%d,"mode":%d,"temperature":%d}' "$amps" "$mode" "$((25+amps/2+id))")
    mosquitto_pub -h broker -q 1 -t "lab/motor0$id/data" -m "$payload" || echo "Broker unavailable" >&2
  done
  tick=$((tick+1))
  if [ "$tick" = "${LAB_STEPS:-0}" ]; then exit 0; fi
  sleep "${LAB_INTERVAL:-1}"
done
