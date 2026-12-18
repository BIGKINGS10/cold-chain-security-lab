"""Cold-store controller (simulated PLC). Modbus/TCP 502, unit 1, NO authentication (as real Modbus).
40001 setpoint (rw), 30001 temperature (ro, drifts towards setpoint). SAFE_LIMITS=1 enables the safety interlock:
setpoints outside -30..-15 C are refused (value kept) and logged."""
import asyncio, os, random
from pymodbus.datastore import ModbusSequentialDataBlock, ModbusSlaveContext, ModbusServerContext
from pymodbus.server import StartAsyncTcpServer
from common import enc, dec, log, SAFE_MIN, SAFE_MAX

SAFE = os.getenv("SAFE_LIMITS") == "1"


class SetpointBlock(ModbusSequentialDataBlock):
    def setValues(self, address, values):
        # pymodbus addresses are 1-based inside the block; register 40001 = address 1
        if address == 1 and values:
            new = dec(values[0]); old = dec(self.getValues(1, 1)[0])
            if SAFE and not (SAFE_MIN <= new <= SAFE_MAX):
                log(src="plc", event="setpoint_rejected", old=old, requested=new, reason="safety interlock -30..-15 C")
                return
            log(src="plc", event="setpoint_changed", old=old, new=new)
        super().setValues(address, values)


hr = SetpointBlock(0, [enc(-20.0)] * 10)
ir = ModbusSequentialDataBlock(0, [enc(-20.0)] * 10)
ctx = ModbusServerContext(slaves=ModbusSlaveContext(hr=hr, ir=ir), single=True)


async def physics():
    temp = -20.0
    while True:
        sp = dec(hr.getValues(1, 1)[0])
        temp += (sp - temp) * 0.15 + random.uniform(-0.2, 0.2)
        ir.setValues(1, [enc(temp)])
        await asyncio.sleep(2)


async def main():
    log(src="plc", event="start", safe_limits=SAFE)
    asyncio.create_task(physics())
    await StartAsyncTcpServer(context=ctx, address=("0.0.0.0", 502))

asyncio.run(main())
