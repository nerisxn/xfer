import socket
from typing import Optional


class USARTRenode:
    """
    UART/USART transport for Renode-simulated bootloader communication.

    Provides a TCP socket interface to communicate with a bootloader instance
    exposing its UART/USART interface through Renode's TCP transport backend.
    Handles connection lifecycle and chunked packet transmission.
    """

    def __init__(self, host: str, port: int) -> None:
        """
        Initialize USART transport configuration.

        Args:
            host: Target host address (typically "127.0.0.1" for local Renode)
            port: TCP port exposed by Renode for the UART/USART interface
        """
        self.host = host
        self.port = port
        self.sock: Optional[socket.socket] = None

    def init(self) -> None:
        """
        Establish TCP connection to the Renode UART/USART endpoint.

        Raises:
            socket.error: If connection to host:port fails
        """
        self.sock = socket.create_connection((self.host, self.port))
        print("TCP CONNECTED")

    def sendchunks(self, packet: bytes, length: int | None = None) -> None:
        """
        Send packet data to bootloader over UART/USART transport.

        Allows sending a subset of the packet by specifying a length parameter,
        enabling chunked transmission for large payloads if needed.

        Args:
            packet: Bytes to transmit
            length: Number of bytes to send (defaults to full packet length)

        Raises:
            RuntimeError: If socket is not connected (init() not called)
        """
        if self.sock is None:
            raise RuntimeError("Socket is not connected. Call init() first.")

        if length is None:
            length = len(packet)

        print(f"SENDING {length} BYTES")
        self.sock.sendall(packet[:length])
        print("SEND COMPLETE")

    def close(self) -> None:
        """
        Close the TCP connection to the bootloader.

        Safe to call multiple times or if connection was never established.
        """
        if self.sock:
            self.sock.close()
            self.sock = None
            print("TCP CLOSED")