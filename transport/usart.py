import socket
from typing import Optional

class USARTRenode:
    def __init__(self, host:str, port:int):
        self.host = host
        self.port = port
        self.sock : Optional[socket.socket] = None

    def init(self)->None:
        
        self.sock=socket. create_connection((self.host, self.port))


    def sendchunks(self, packet:bytes, length: int | None = None):

        if self.sock is None:
            raise RuntimeError("Socket is not connected")

        if length is None:
            length = len(packet)

        self.sock.sendall(packet[:length])


    def close(self):
        if self.sock:
            self.sock.close()