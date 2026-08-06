from typing import Literal

ByteOrder = Literal["little", "big"]


def encode_field(key: str, value, byteorder: ByteOrder) -> bytearray:
    key_bytes = key.encode("utf-8")

    if isinstance(value, bool):
        value_bytes = (1 if value else 0).to_bytes(1, byteorder)
        value_type = 3

    elif isinstance(value, int):
        value_bytes = value.to_bytes(4, byteorder, signed=True)
        value_type = 1

    elif isinstance(value, str):
        value_bytes = value.encode("utf-8")
        value_type = 2

    else:
        raise ValueError(f"Unsupported value type: {type(value)}")

    field = bytearray()

    # key length
    field.extend(len(key_bytes).to_bytes(2, byteorder))

    # key
    field.extend(key_bytes)

    # type
    field.extend(value_type.to_bytes(1, byteorder))

    # value length
    field.extend(len(value_bytes).to_bytes(2, byteorder))

    # value
    field.extend(value_bytes)

    return field


def encode_section(section: dict, byteorder: ByteOrder, prefix: str = "") -> bytes:
    data = bytearray()

    for key, value in section.items():
        full_key = f"{prefix}.{key}" if prefix else key

        if isinstance(value, dict):
            data.extend(encode_section(value, byteorder, full_key))
        else:
            data.extend(encode_field(full_key, value, byteorder))

    data = bytes(data)

    return data


def build_header(config: dict) -> bytes:
    package = config["package"]
    byteorder = package["byteorder"]

    return encode_section(package["header"], byteorder)
