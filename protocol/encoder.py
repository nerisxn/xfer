
def encode(header:bytes, payload:bytes, checksum: bytes | None=None):
    if not header:
        raise ValueError("No header")

    if not payload:
        raise ValueError("No payload")


     
    body = header + payload

    if checksum is None:
        return body

    else:
        data = body + checksum
        return data