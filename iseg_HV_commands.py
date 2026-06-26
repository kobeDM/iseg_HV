import serial
import time

MODULE = "NHS"
port = "/dev/ttyUSB1"
bar = 9600
cmd_str = str.encode('*IDN?\r\n')
num_ch = 6
#voltage
cmd_ON_voltage = ':VOLT ON,(@CHANNEL)\r\n'
cmd_set_voltage = ':VOLT VALUE,(@CHANNEL)\r\n'
cmd_read_voltage = ':READ:VOLT?(@CHANNEL)\r\n'
cmd_get_voltage = ':MEAS:VOLT?(@CHANNEL)\r\n'
cmd_OFF_voltage = 'VOLT OFF(@CHANNEL)\r\n'


#current
cmd_set_current = ':CURR (@CHANNEL)\r\n'
cmd_get_current = ':MEAS:CURR?(@CHANNEL)\r\n'

def query_value(querystr, dev):
    
    try:
        dev.write(querystr)
        dev.readline()

        reply_undecoded = dev.read(100)

        if len(reply_undecoded) == 0:

            return -1
        if reply_undecoded[0:1] == b'\x9c':

            return -1

        reply = reply_undecoded.decode('utf-8')
        reply = reply.replace('V','')
        reply = reply.replace('A','')
        return reply

        
    except serial.serialutil.SerialException:
        return -1


def iseg_search(ports):
    for i in range(len(ports)):
        dev = serial.Serial(ports[i], bar, timeout=1, xonxoff=True, bytesize=serial.EIGHTBITS, stopbits=serial.STOPBITS_ONE, parity=serial.PARITY_NONE)
        reply = query_value(cmd_str,dev)
        print(reply)
        
        #if "NHS" in reply and "iseg" in reply:
        if reply.find("iseg") >= 0 and reply.find("NHS") >= 0:
            print(MODULE+" found")
            
            return ports[i]


        

