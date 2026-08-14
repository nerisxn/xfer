import zlib
from typing import Literal

ByteOrder = Literal["little", "big"]


def crc32(data: bytes, byte_order: ByteOrder) -> bytes:
    """
    Calculate CRC32 checksum and encode as bytes.

    Computes a 32-bit CRC checksum of the input data using the zlib algorithm
    and returns it as a 4-byte sequence in the specified byte order. This checksum
    can be appended to a firmware package for integrity verification by the bootloader.

    Args:
        data: Input bytes to calculate checksum for
        byte_order: Byte order for encoding ("little" or "big")

    Returns:
        CRC32 checksum as 4 bytes in the specified byte order

    Example:
        >>> checksum = crc32(b'\xDE\xAD\xBE\xEF', "little")
        >>> checksum = crc32(b'\xDE\xAD\xBE\xEF', "big")
    """
    # Calculate 32-bit CRC checksum using zlib algorithm
    value = zlib.crc32(data)

    # Encode checksum as 4-byte integer with specified byte order
    return value.to_bytes(4, byte_order)