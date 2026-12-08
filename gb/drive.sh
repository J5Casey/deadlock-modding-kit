#!/bin/sh
python3 -c '
import socket,sys
s=socket.socket(socket.AF_UNIX); s.connect("/tmp/claude-1000/s/856799703827/scratchpad/gb.sock")
s.sendall(sys.stdin.read().encode()+b"\0"); s.shutdown(socket.SHUT_WR)
d=b""
while (x:=s.recv(65536)): d+=x
print(d.decode())'
