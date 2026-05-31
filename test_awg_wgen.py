import pyvisa
import time

rm = pyvisa.ResourceManager('@py')
res_name = None
for r in rm.list_resources():
    if '1183' in r or '1204' in r or '04B4' in r.upper() or '049F' in r.upper():
        res_name = r
        break

if not res_name:
    print("No Hantek found")
    exit(1)

inst = rm.open_resource(res_name)
inst.timeout = 5000
inst.read_termination = None
inst.write_termination = '\n'

print("IDN:", inst.query("*IDN?"))

commands = [
    ":WGEN:FUNC SQU",
    ":WGEN:FREQ 1000",
    ":WGEN:VOLT 2",
    ":WGEN:OUTP ON"
]

for cmd in commands:
    print(f"Sending: {cmd}")
    inst.write(cmd)
    time.sleep(0.5)

print("Done. Did the scope change to square wave 1kHz?")
