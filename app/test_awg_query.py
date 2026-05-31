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
    ":SOURce:FUNCtion?",
    ":SOURce:FREQuency?",
    ":SOURce:VOLTage?",
    ":OUTPut?",
    "WGEN:FUNC?",
    "WGEN:FREQ?"
]

for cmd in commands:
    inst.write(cmd)
    time.sleep(0.1)
    try:
        ans = inst.read_raw()
        print(f"{cmd} -> {ans}")
    except Exception as e:
        print(f"{cmd} -> Error: {e}")
