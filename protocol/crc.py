import zlib
from typing  import Literal

ByteOrder = Literal["little", "big"]

def crc32(data:bytearray, byte_order: ByteOrder) -> bytes:
    value = zlib.crc32(data)

    return value.to_bytes(4, byte_order)