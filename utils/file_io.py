from pathlib import Path
from typing import Any


def read_file(path: Path, mode: str) -> Any:
    """
    Read file contents from disk.

    Provides a simple wrapper around file I/O operations to handle both
    text and binary file reads with explicit mode specification.

    Args:
        path: Path to the file to read
        mode: File open mode ("r" for text, "rb" for binary)

    Returns:
        File contents as string (text mode) or bytes (binary mode)

    Raises:
        FileNotFoundError: If file does not exist
        IOError: If file cannot be read

    Example:
        >>> config = read_file(Path("config.yml"), "r")
        >>> binary = read_file(Path("firmware.bin"), "rb")
    """
    with open(path, mode) as file:
        return file.read()


def write_file(path: Path, data: Any, mode: str) -> bool:
    """
    Write data to file on disk.

    Provides a simple wrapper around file I/O operations to handle both
    text and binary file writes with explicit mode specification.

    Args:
        path: Path to the file to write
        data: Content to write (string for text mode, bytes for binary mode)
        mode: File open mode ("w" for text, "wb" for binary)

    Returns:
        True if write successful

    Raises:
        OSError: If file cannot be written
        PermissionError: If insufficient permissions to write file

    Example:
        >>> write_file(Path("config.yml"), yaml_content, "w")
        >>> write_file(Path("firmware.pkg"), binary_data, "wb")
    """
    with open(path, mode) as file:
        file.write(data)

    return True
