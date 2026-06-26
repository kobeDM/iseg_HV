#! /usr/bin/sudo  /usr/bin/python3
import serial
import time
import re
import sys
import datetime
import os
import argparse

import iseg_HV_commands as iseg_HV

default_directory="/home/msgc/iseg_HV"
default_filetag="_3"

config_output = 'both'
MODULE="NHS"
sql_dbname=MODULE

ocsv, odb = True, True
if config_output == 'db':
    ocsv, odb = False, True
if config_output == 'both':
    ocsv, odb = True, True

# Returns the value (0 or 1) of a given bit position in a given number
def get_bit(number, pos):
    return (int(number) & 2**pos) / 2**pos

def port_search():
    bar=9600
    ser=''#bar=9600
    serno=[] # get COM port that succeeded in connection to N1471
    for i in range(32):	
        port = '/dev/ttyUSB'+str(i)
        try:
            ser = serial.Serial(port, bar)
            serno.append(port)
            ser.close()		
        except:
            None
    return serno

print("### Read "+MODULE+" ###")

# parser 
parser = argparse.ArgumentParser(description='iseg HV read')
parser.add_argument('-d', '--directory', default=default_directory, help='output directory')
parser.add_argument('-t', '--file_tag', default=default_filetag, help='file tag')
args=parser.parse_args();
dirname=args.directory
filetag=args.file_tag

if dirname[-1] != "/":
    dirname=dirname+"/"

#database check              
if odb:
    from influxdb import InfluxDBClient
    client = InfluxDBClient( host = "10.37.0.136",
                             port = "8086",
                             username = "root",
                             password = "root",
                             database = "pixel" )

print("### Search for "+MODULE+" ###")

port = '/dev/ttyUSB1'

print(str(MODULE)+" USB port="+str(port))
#ports=port_search() #search for active ports
#print(ports)
#port=-1
#port=iseg_HV.iseg_search(ports)
#while type(port) == int:
#   print(".",end="")
#  port=iseg_HV.iseg_search(ports)


print(str(MODULE)+" USB port="+str(port))
dev = serial.Serial(port, iseg_HV.bar, timeout=1, xonxoff=True, bytesize=serial.EIGHTBITS, stopbits=serial.STOPBITS_ONE, parity=serial.PARITY_NONE)

today = datetime.date.today()
#print (today)
todaydetail  =    datetime.datetime.today()
fout = dirname
fout += '{0:%Y%m%d}'.format(today)
fout += filetag
f = open(fout,'a')
todaydetail  =    datetime.datetime.today()

while True:
    tmp_today = datetime.date.today()
    if today != tmp_today:
        #print (tmp_today)
        today = tmp_today

        fout = dirname
        fout += '{0:%Y%m%d}'.format(today)
        fout += filetag
        f = open(fout,'a')
        
    todaydetail  =    datetime.datetime.today()
    currents=[]
    voltages=[]

        

    for ch in range(iseg_HV.num_ch):
            cmd_HV=str.encode(iseg_HV.cmd_get_voltage.replace("CHANNEL",str(ch)))
            cmd_curr = str.encode(iseg_HV.cmd_get_current.replace("CHANNEL",str(ch)))
            ret_HV=iseg_HV.query_value(cmd_HV,dev)
            ret_curr=iseg_HV.query_value(cmd_curr,dev)
            if type(ret_HV) != int:
                voltages.append(ret_HV.replace("\r",""))
                cmd=str.encode(iseg_HV.cmd_get_current.replace("CHANNEL",str(ch)))
                currents.append(ret_curr.replace("\r",""))
                #ret=iseg_HV.query_value(cmd,dev)
                print(ret_HV)
                print(ret_curr)
        
    print  (todaydetail.strftime("%Y/%m/%d/%H:%M:%S "),end="")
    print  (todaydetail.strftime("%Y/%m/%d/%H:%M:%S "),end="",file=f)
    if len(voltages)==iseg_HV.num_ch and len(currents)==iseg_HV.num_ch:
        if ocsv:   
            for ch in range(iseg_HV.num_ch):
                print("%.1f %.3f "  % (float(voltages[ch]),float(currents[ch])),end="")            
                print("%.1f %.3f "  % (float(voltages[ch]),float(currents[ch])),end="",file=f)
                print("")
                print("",file=f) 
        if odb:
            date_now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            utctime = datetime.datetime.utcnow()
            json_data = [
                {
                    'measurement' : "HV",
                    'fields' : {
                        'ch0_V' : float(voltages[0]),
                        'ch0_I' : float(currents[0]),
                        'ch1_V' : float(voltages[1]),
                        'ch1_I' : float(currents[1]),
                        'ch2_V' : float(voltages[2]),
                        'ch2_I' : float(currents[2]),
                        'ch3_V' : float(voltages[3]),
                        'ch3_I' : float(currents[3]),
                        'ch4_V' : float(voltages[4]),
                        'ch4_I' : float(currents[4]),
                        'ch5_V' : float(voltages[5]),
                        'ch5_I' : float(currents[5]),
                        
                    },
                    'time' : utctime,
                    'tags' : {
                        'host' : "iseg_HV",
                        'device' : "iseg_HV"
                    }
                }
            ]

            result = client.write_points( json_data )



