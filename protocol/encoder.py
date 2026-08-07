from .crc import crc32
from typing  import Literal


ByteOrder = Literal["little", "big"]


def encode(header:bytes, payload:bytes,byteorder:ByteOrder, crc_enabled: bool = False, ):
    if not header:
        raise ValueError("No header")

    if not payload:
        raise ValueError("No payload")


     
    body = header + payload

    if crc_enabled:
        print("crc enabled")

        body += crc32(body, byteorder)
        print("crc complete")

    return body

  