"""Run from repository root with Python 3.11+, PyYAML and POSIX sh."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import tomllib
import yaml

with tempfile.TemporaryDirectory() as tmp:
    pub = Path(tmp, "mosquitto_pub")
    pub.write_text('#!/bin/sh\necho "$6 $8"\n')
    pub.chmod(0o700)
    env = dict(os.environ, PATH=tmp+":"+os.environ["PATH"], LAB_STEPS="120", LAB_INTERVAL="0")
    lines = subprocess.check_output(["sh", "simulate.sh"], env=env, text=True).splitlines()
assert len(lines) == 360
dashboard = json.loads(Path("dashboards/motors.json").read_text())
assert len(dashboard["panels"]) == 9
for i in range(3):
    asset = f"motor0{i+1}"
    rows = [json.loads(s.split(" ", 1)[1]) for s in lines if s.startswith(f"lab/{asset}/data ")]
    assert [sum(r["mode"] == m for r in rows) for m in range(4)] == [15,25,70,10]
    for r in rows:
        assert (r["amps"] == 0) == (r["mode"] == 0)
        assert (r["amps"] >= 45) == (r["mode"] == 3)
    for field in ("amps","temperature","mode"):
        assert any(asset in p["targets"][0]["query"] and f'"{field}"' in p["targets"][0]["query"]
                   for p in dashboard["panels"])
for path in Path(".").rglob("*.yaml"):
    yaml.safe_load(path.read_text())
conf = tomllib.loads(Path("telegraf.conf").read_text())
assert conf["inputs"]["mqtt_consumer"][0]["topics"] == ["lab/+/data"]
print("PASS | 360 samples | 3 motors | 9 queries | YAML + TOML")
