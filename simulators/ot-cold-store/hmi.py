"""HMI + telemetry gateway: reads setpoint and temperature through the conduit every 10 s and publishes JSON
(stdout = the 'cloud' feed). Writes the legitimate setpoint -20 C once at start (an operator action)."""
import os, time
from pymodbus.client import ModbusTcpClient
from common import dec, enc, log, SETPOINT_REG, TEMP_REG

HOST = os.getenv("TARGET", "gw")
time.sleep(4)
c = ModbusTcpClient(HOST, port=502)
c.connect(); c.write_register(SETPOINT_REG, enc(-20.0), slave=1)
log(src="hmi", event="operator_setpoint", value=-20.0)
while True:
    try:
        if not c.connected: c.connect()
        sp = c.read_holding_registers(SETPOINT_REG, count=1, slave=1); t = c.read_input_registers(TEMP_REG, count=1, slave=1)
        log(src="hmi", event="telemetry", asset="coldstore-1", setpoint=dec(sp.registers[0]), temperature=dec(t.registers[0]))
    except Exception as e:
        log(src="hmi", event="error", error=str(e))
    time.sleep(10)
