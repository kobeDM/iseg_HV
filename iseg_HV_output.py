import serial
import time
import re
import sys
import datetime
import os
import argparse

import iseg_HV_commands as iseg_HV

default_directory = "/home/msgc/iseg_HV"

MODULE="NHS"

def port_search():
    bar=9600
    ser=''#bar=9600
    serno=[] #成功したCOMポート番号を格納（Pythonで使う番号そのもの）
    for i in range(32): 
        port = '/dev/ttyUSB'+str(i)
        try:
            ser = serial.Serial(port, bar)
            serno.append(port)
            ser.close()         
        except serial.SerialException:
            pass
    return serno

#parser
parser = argparse.ArgumentParser(description='CAEN HV read')
parser.add_argument('arg1',help='ch (0-5)',type=int)
parser.add_argument('arg2',help='V',type=float)

args=parser.parse_args();
ch=args.arg1
V_set=args.arg2
print("  Output "+str(V_set)+"V on channle "+str(ch))

if ch<0 or  ch>5 :
    print("channel"+str(ch)+" is out of range. (must be in 0-5)")
    exit(1)
    
if V_set>0 :
    V_set=-V_set

ports=port_search() #search for active ports
print("ports =", ports)
port = '/dev/ttyUSB1'
#port=iseg_HV.iseg_search(ports)

print("  Search for "+MODULE,end=" ",flush=True)


dev = serial.Serial(port, iseg_HV.bar, timeout=1, xonxoff=True, bytesize=serial.EIGHTBITS, stopbits=serial.STOPBITS_ONE, parity=serial.PARITY_NONE)

print(dev)

quelystr=str( iseg_HV.query_value( iseg_HV.cmd_str, dev ) )


#switch on
print("setting on...",end="")
cmd_ON=str.encode(iseg_HV.cmd_ON_voltage.replace("CHANNEL",str(ch)))
print(cmd_ON)
quelystr=str(iseg_HV.query_value(cmd_ON,dev))
#print("done")

#set voltage
print("setting voltage...",end="")
cmd_HV=str.encode(iseg_HV.cmd_set_voltage.replace("CHANNEL",str(ch)).replace("VALUE",str(V_set)))
quelystr=str(iseg_HV.query_value(cmd_HV,dev))
print(quelystr)
print("done")
#monitor()
