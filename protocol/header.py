from typing import Literal

ByteOrder = Literal["little", "big"]


def encode_field(key: str, value, byteorder: ByteOrder) -> bytearray:
    """
    Encode a single header field as a TLV (Type-Length-Value) structure.

    Converts a key-value pair into a serialized format consisting of:
    - Key length (2 bytes)
    - Key (UTF-8 encoded)
    - Type identifier (1 byte)
    - Value length (2 bytes)
    - Value (type-specific encoding)

    Supported types are:
    - bool (type 3): Encoded as 1 byte (0 or 1)
    - int (type 1): Encoded as 4-byte signed integer
    - str (type 2): Encoded as UTF-8 bytes

    Args:
        key: Field key name
        value: Field value (bool, int, or str)
        byteorder: Byte order for multi-byte encoding ("little" or "big")

    Returns:
        Encoded field as bytearray in TLV format

    Raises:
        ValueError: If value type is not bool, int, or str

    Example:
        >>> field = encode_field("version", "1.0.0", "little")
        >>> field = encode_field("enabled", True, "little")
    """
    key_bytes = key.encode("utf-8")

    # Determine value type and encode accordingly
    if isinstance(value, bool):
        value_bytes = (1 if value else 0).to_bytes(1, byteorder)
        value_type = 3
    elif isinstance(value, int):
        value_bytes = value.to_bytes(4, byteorder, signed=False)
        value_type = 1
    elif isinstance(value, str):
        value_bytes = value.encode("utf-8")
        value_type = 2
    else:
        raise ValueError(f"Unsupported value type: {type(value)}")

    # Construct TLV structure: key_len | key | type | value_len | value
    field = bytearray()
    field.extend(len(key_bytes).to_bytes(2, byteorder))
    field.extend(key_bytes)
    field.extend(value_type.to_bytes(1, byteorder))
    field.extend(len(value_bytes).to_bytes(2, byteorder))
    field.extend(value_bytes)

    return field


def encode_section(section: dict, byteorder: ByteOrder, prefix: str = "") -> bytes:
    """
    Recursively encode a configuration section into a flat list of TLV fields.

    Traverses nested dictionaries and encodes each leaf value as a TLV field.
    Nested keys are prefixed with dot notation (e.g., "header.magic").

    Args:
        section: Dictionary containing configuration values or nested dicts
        byteorder: Byte order for multi-byte encoding ("little" or "big")
        prefix: Dot-separated prefix for nested keys (used during recursion)

    Returns:
        Encoded section as bytes containing concatenated TLV fields

    Example:
        >>> config = {"magic": 0xDEADBEEF, "version": "1.0.0"}
        >>> encoded = encode_section(config, "little")
    """
    data = bytearray()

    for key, value in section.items():
        # Build full key path for nested dictionaries
        full_key = f"{prefix}.{key}" if prefix else key

        # Recursively process nested dictionaries, otherwise encode as field
        if isinstance(value, dict):
            data.extend(encode_section(value, byteorder, full_key))
        else:
            data.extend(encode_field(full_key, value, byteorder))

    return bytes(data)


def build_header(config: dict, payload_size: int) -> bytes:
    """
    Build the package header from configuration.

    Extracts the header section from the package configuration and encodes it
    according to the specified byte order.

    Args:
        config: Full application configuration dict with "package" key

    Returns:
        Encoded header bytes

    Example:
        >>> header = build_header(config)
    """
    package = config["package"]
    byteorder = package["byteorder"]

    header_config = dict(package["header"])
    header_config["payload_size"] = payload_size

    return encode_section(header_config, byteorder)
