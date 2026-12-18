"""Modbus/TCP conduit gateway with deep packet inspection (the 'industrial firewall' of labs 7.4/7.5).
MODE=monitor: forward everything, log every request. MODE=enforce: reads (FC 3/4) from anyone; writes (FC 6/16)
only from ALLOW_WRITE_FROM; everything else answered with Modbus exception 01 (illegal function) and logged."""
import asyncio, os, struct
from common import dec, log

UPSTREAM = os.getenv("UPSTREAM", "plc"); MODE = os.getenv("MODE", "monitor")
ALLOW = set(filter(None, os.getenv("ALLOW_WRITE_FROM", "").split(",")))
FC = {1: "read_coils", 2: "read_discrete", 3: "read_holding", 4: "read_input", 5: "write_coil", 6: "write_register", 15: "write_coils", 16: "write_registers"}


def inspect(pdu: bytes):
    fc = pdu[0]; reg = val = None
    if len(pdu) >= 5: reg = struct.unpack(">H", pdu[1:3])[0]
    if fc == 6 and len(pdu) >= 5: val = dec(struct.unpack(">H", pdu[3:5])[0])
    if fc == 16 and len(pdu) >= 8: val = dec(struct.unpack(">H", pdu[6:8])[0])
    return fc, reg, val


async def handle(cr, cw):
    src = cw.get_extra_info("peername")[0]
    ur, uw = await asyncio.open_connection(UPSTREAM, 502)
    try:
        while True:
            hdr = await cr.readexactly(7)
            tid, pid, length, unit = struct.unpack(">HHHB", hdr)
            pdu = await cr.readexactly(length - 1)
            fc, reg, val = inspect(pdu)
            write = fc in (5, 6, 15, 16)
            allowed = MODE == "monitor" or not write or src in ALLOW
            log(src="gw", mode=MODE, client=src, unit=unit, fc=fc, op=FC.get(fc, str(fc)), register=reg, value=val,
                write=write, action="forward" if allowed else "BLOCK")
            if not allowed:
                cw.write(struct.pack(">HHHBBB", tid, pid, 3, unit, fc | 0x80, 0x01)); await cw.drain(); continue
            uw.write(hdr + pdu); await uw.drain()
            rh = await ur.readexactly(7); rl = struct.unpack(">H", rh[4:6])[0]
            cw.write(rh + await ur.readexactly(rl - 1)); await cw.drain()
    except (asyncio.IncompleteReadError, ConnectionError):
        pass
    finally:
        cw.close(); uw.close()


async def main():
    log(src="gw", event="start", mode=MODE, allow_write_from=sorted(ALLOW))
    srv = await asyncio.start_server(handle, "0.0.0.0", 502)
    async with srv: await srv.serve_forever()

asyncio.run(main())
