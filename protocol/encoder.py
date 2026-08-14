from .crc import crc32
from typing import Literal


ByteOrder = Literal["little", "big"]


def encode(
    header: bytes,
    payload: bytes,
    byteorder: ByteOrder,
    crc_enabled: bool = False,
) -> bytes:
    """
    Encode a firmware package by combining header, payload, and optional CRC.

    Constructs the bootloader-compatible package format by concatenating the
    header and payload, and optionally appending a CRC checksum for integrity
    verification.

    Args:
        header: Package header containing metadata (magic, version, etc.)
        payload: Raw firmware binary payload
        byteorder: Byte order for multi-byte values ("little" or "big")
        crc_enabled: If True, calculate and append CRC checksum to package

    Returns:
        Encoded package bytes in the format: [header][payload][crc (optional)]

    Raises:
        ValueError: If header or payload is empty

    Example:
        >>> header = b'\xDE\xAD\xBE\xEF'
        >>> payload = b'\x00\x01\x02\x03'
        >>> package = encode(header, payload, "little", crc_enabled=True)
    """
    if not header:
        raise ValueError("No header")

    if not payload:
        raise ValueError("No payload")

    # Combine header and payload into package body
    body = header + payload

    # Append CRC checksum if enabled for integrity verification
    if crc_enabled:
        body += crc32(body, byteorder)

    return body
