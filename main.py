import argparse
import yaml
from pathlib import Path


from transport.usart import USARTRenode

from protocol import crc, encoder, header
from utils.file_io import read_file, write_file


def parse():
    parser = argparse.ArgumentParser(
        prog = "xfer",
        description= "Package and transfer firmware files"
     )

    parser.add_argument(
        "command",
        choices=["package", "transfer", "deploy"],
        help="Operation to perfom"
    )
    parser.add_argument(
        "-c",
        "--config",
        required= True,
        help="Path to the config file"
    )

    return parser.parse_args()


class IO_Config:

    def __init__(
            self, 
            path:Path, 
            ) -> None:
        
        self.path = path


    def read_config(self):
        try:
            p = self.path

            data = read_file(p, "r")

            if not data:
                raise ValueError(f"Config file is empty: {p}")

            config = yaml.safe_load(data)

            if not config:
                raise ValueError(f"No configurations found: {p}")

            return config

        except yaml.YAMLError as e:
            p = self.path
            raise ValueError(f"Invalid YAML file: {p}") from e

    def write_config(self, config):
            
        try:

            data = yaml.safe_dump(config)

            p = self.path
             
            p.parent.mkdir(parents=True, exist_ok=True)

            return write_file(p,data,"w")
        
        except OSError as e:
            raise OSError(f"Could not write config: {self.path}") from e



class IO_Bin:
    def __init__(
            self, 
            read_path:Path | None = None, 
            write_path:Path | None = None) -> None:
        self.read_path = read_path
        self.write_path = write_path


    def read_bin(self):

        try: 

            if self.read_path is None:
                raise ValueError("Input path is not configured")
    
            data = read_file(self.read_path,"rb")
            return data
        
        except FileNotFoundError as e:
            raise FileNotFoundError(f"Missing file: {self.read_path}") from e



    def write_bin(self, payload):

        if self.write_path is None:
            raise ValueError ("Output path is not configured")
        
        self.write_path.parent.mkdir(parents=True, exist_ok=True)

        write_file(self.write_path,payload,"wb")

        return True




class Commands:

    def __init__(self, config: dict, io:IO_Config) -> None:
        self.config = config
        self.io = io
        self.pkg = self.config["package"]

        payload_path = self.pkg["payload"].get("path")

        if payload_path is None:
            raise ValueError("Missing payload path")

        self.path = Path(payload_path)

        self.io_bin = IO_Bin(read_path=self.path)
        


    def package(self):
    
        output_path = self.pkg["output"].get("path")
        crc_enabled = self.pkg["crc"].get("enabled")

        head = header.build_header(self.config)
        
        payload = self.io_bin.read_bin()

        checksum = None

        if crc_enabled:

            byteorder = self.pkg["byteorder"]
            checksum = crc.crc32(payload, byteorder)

        else:
            checksum = None
        

        encoded = encoder.encode(
            head,  
            payload, 
            checksum)

        update_config = False

        if output_path:
            output_path =  Path(output_path)

        else:
            output_path = Path("xfer.pkg")
            self.pkg["output"]["path"] = str(output_path)
            update_config = True

        self.io_bin.write_path = output_path

        write = self.io_bin.write_bin(encoded)

        if write and update_config:

            self.io.write_config(self.config)

        self.io_bin.write_path = None
        return write


    def transfer(self):

        pkg = self.config["package"]
        output = pkg["output"].get("path")

        if output is None:
            raise ValueError("Missing package output path")

        self.io_bin.read_path = Path(output)

        payload = self.io_bin.read_bin()

        transport = self.config["transport"]

        protocol = transport["protocol"]

        host = transport["host"]
        port = transport["port"]

        if protocol in ("usart", "uart"):
            usart = USARTRenode(host, port)

            usart.init()

            usart.sendchunks(payload)

            usart.close()

            self.io_bin.read_path = None

            return True

        raise ValueError(f"Unsupported protocol: {protocol}")


    def deploy(self):

        if self.package():
        
            return self.transfer()

        return False


            


def main():

    try:
        args = parse()

        config_path = Path(args.config)

        io_config = IO_Config(config_path)

        config = io_config.read_config()

        if not config:
            raise ValueError ("No configurations found")

        commands = Commands(config, io_config)
        
        if args.command == "package":
            commands.package()

        elif args.command == "transfer":
            commands.transfer()

        elif args.command == "deploy":
            commands.deploy()

    except FileNotFoundError as e:
        print(f"File error: {e}")

    except OSError as e:
        print(f"Storage error: {e}")

    except ValueError as e:
        print(f"Configuration error: {e}")

if __name__ == "__main__":
    main()