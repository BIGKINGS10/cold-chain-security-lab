"""Shared helpers: temperatures are stored as signed 16-bit tenths of a degree C."""
import json, time

SETPOINT_REG = 0      # holding register 40001
TEMP_REG = 0          # input register 30001
SAFE_MIN, SAFE_MAX = -30.0, -15.0


def enc(c: float) -> int:
    return int(round(c * 10)) & 0xFFFF


def dec(v: int) -> float:
    return (v - 0x10000 if v & 0x8000 else v) / 10


def log(**kv):
    kv = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **kv}
    print(json.dumps(kv), flush=True)
