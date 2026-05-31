import pyvisa
import time

rm = pyvisa.ResourceManager('@py')
res_name = None
for r in rm.list_resources():
    if '1183' in r or '1204' in r or '04B4' in r.upper() or '049F' in r.upper():
        res_name = r
        break

inst = rm.open_resource(res_name)
inst.timeout = 5000
inst.read_termination = None
inst.write_termination = '\n'

def test_cmd(cmd):
    print(f"\nSending: {cmd}")
    inst.write(cmd)
    time.sleep(0.1)
    
test_cmd(":SOURce:FUNCtion SQUare")
test_cmd(":SOUR:FUNC SQU")
test_cmd(":WGEN:FUNC SQU")
test_cmd(":WGEN:FUNCtion SQUare")
test_cmd(":AWG:FUNC SQU")

test_cmd(":SOURce:FREQuency 2000")
test_cmd(":WGEN:FREQ 2000")

test_cmd(":OUTPut ON")
test_cmd(":WGEN:OUTPut ON")
test_cmd(":SOURce:OUTPut ON")

# Let's test arbitrary commands that should work on AWG
test_cmd(":WAVeform:SOURce AWG")
test_cmd(":WAVeform:SOURce GEN")

