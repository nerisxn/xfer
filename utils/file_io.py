from pathlib import Path
from os import PathLike
from typing import Any

def read_file(path: Path, mode:str)->Any:

    with open(path, mode) as file:
        return file.read()



def write_file(path: Path, data, mode:str):

    with open(path, mode) as file:
        file.write(data)

    return True
