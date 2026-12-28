#!/bin/sh
python3 -c '
import socket,sys
s=socket.socket(socket.AF_UNIX); import os; s.connect(os.environ.get("GB_SOCK", "/tmp/gb-driver.sock"))
s.sendall(sys.stdin.read().encode()+b"\0"); s.shutdown(socket.SHUT_WR)
d=b""
while (x:=s.recv(65536)): d+=x
print(d.decode())'
