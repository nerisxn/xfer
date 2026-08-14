import argparse
import yaml
from pathlib import Path


from transport.usart import USARTRenode

from protocol import encoder, header
from utils.file_io import read_file, write_file


def parse() -> argparse.Namespace:
    """
    Parse command-line arguments for xfer CLI.

    Returns:
        Parsed arguments containing command and config path

    Raises:
        SystemExit: If required arguments are missing or invalid
    """
    parser = argparse.ArgumentParser(
        prog="xfer",
        description="Package and transfer firmware files to embedded bootloader"
    )

    parser.add_argument(
        "command",
        choices=["package", "transfer", "deploy"],
        help="Operation to perform"
    )
    parser.add_argument(
        "-c",
        "--config",
        required=True,
        help="Path to the YAML configuration file"
    )

    return parser.parse_args()


class IO_Config:
    """
    Handle reading and writing YAML configuration files.

    Manages the bootloader configuration lifecycle, including validation
    and serialization of package and transport settings.
    """

    def __init__(self, path: Path) -> None:
        """
        Initialize configuration file handler.

        Args:
            path: Path to the YAML configuration file
        """
        self.path = path

    def read_config(self) -> dict:
        """
        Read and parse YAML configuration file.

        Returns:
            Parsed configuration dictionary

        Raises:
            ValueError: If file is empty, contains invalid YAML, or has no configurations
            FileNotFoundError: If configuration file does not exist
        """
        try:
            data = read_file(self.path, "r")

            if not data:
                raise ValueError(f"Config file is empty: {self.path}")

            config = yaml.safe_load(data)

            if not config:
                raise ValueError(f"No configurations found: {self.path}")

            return config

        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML file: {self.path}") from e

    def write_config(self, config: dict) -> bool:
        """
        Write configuration dictionary to YAML file.

        Creates parent directories if they do not exist.

        Args:
            config: Configuration dictionary to write

        Returns:
            True if write successful

        Raises:
            OSError: If file cannot be written
        """
        try:
            data = yaml.safe_dump(config)

            # Ensure parent directories exist before writing
            self.path.parent.mkdir(parents=True, exist_ok=True)

            return write_file(self.path, data, "w")

        except OSError as e:
            raise OSError(f"Could not write config: {self.path}") from e


class IO_Bin:
    """
    Handle reading and writing binary firmware files.

    Manages binary payload I/O for both raw firmware and packaged binaries.
    """

    def __init__(
            self,
            read_path: Path | None = None,
            write_path: Path | None = None) -> None:
        """
        Initialize binary file handler.

        Args:
            read_path: Path to read firmware binary from (optional)
            write_path: Path to write packaged binary to (optional)
        """
        self.read_path = read_path
        self.write_path = write_path

    def read_bin(self) -> bytes:
        """
        Read binary firmware file.

        Returns:
            Binary file contents

        Raises:
            ValueError: If read path is not configured
            FileNotFoundError: If binary file does not exist
        """
        try:
            if self.read_path is None:
                raise ValueError("Input path is not configured")

            data = read_file(self.read_path, "rb")
            return data

        except FileNotFoundError as e:
            raise FileNotFoundError(f"Missing file: {self.read_path}") from e

    def write_bin(self, payload: bytes) -> bool:
        """
        Write binary payload to file.

        Creates parent directories if they do not exist.

        Args:
            payload: Binary data to write

        Returns:
            True if write successful

        Raises:
            ValueError: If write path is not configured
        """
        if self.write_path is None:
            raise ValueError("Output path is not configured")

        # Ensure parent directories exist before writing
        self.write_path.parent.mkdir(parents=True, exist_ok=True)

        write_file(self.write_path, payload, "wb")

        return True


class Commands:
    """
    Orchestrate firmware packaging and transfer operations.

    Implements the three core workflows: package, transfer, and deploy.
    Coordinates between configuration, file I/O, and transport layers.
    """

    def __init__(self, config: dict, io: IO_Config) -> None:
        """
        Initialize command handler with configuration and I/O.

        Args:
            config: Parsed configuration dictionary
            io: Configuration file handler instance

        Raises:
            ValueError: If payload path is not configured
        """
        self.config = config
        self.io = io
        self.pkg = self.config["package"]

        payload_path = self.pkg["payload"].get("path")

        if payload_path is None:
            raise ValueError("Missing payload path in configuration")

        self.path = Path(payload_path)
        self.io_bin = IO_Bin(read_path=self.path)

    def package(self) -> bool:
        """
        Package raw firmware with header and optional CRC.

        Reads the raw firmware binary, constructs the bootloader-compatible
        header, optionally calculates CRC, and writes the packaged firmware
        to the configured output path.

        Returns:
            True if packaging successful

        Raises:
            ValueError: If required configuration is missing
            FileNotFoundError: If payload file not found
        """
        output_path = self.pkg["output"].get("path")
        crc_enabled = self.pkg["crc"].get("enabled")
        byteorder = self.pkg["byteorder"]

        # Read raw firmware payload
        payload = self.io_bin.read_bin()

        # Build package header from configuration
        head = header.build_header(self.config, len(payload))

       

        # Encode header and payload with optional CRC
        encoded = encoder.encode(
            head,
            payload,
            byteorder,
            crc_enabled)

        update_config = False

        # Use configured output path or default to xfer.pkg
        if output_path:
            output_path = Path(output_path)
        else:
            output_path = Path("xfer.pkg")
            self.pkg["output"]["path"] = str(output_path)
            update_config = True

        # Write packaged firmware to output file
        self.io_bin.write_path = output_path
        write = self.io_bin.write_bin(encoded)

        # Update configuration if default path was used
        if write and update_config:
            self.io.write_config(self.config)

        self.io_bin.write_path = None
        return write

    def transfer(self) -> bool:
        """
        Transfer packaged firmware to bootloader over configured transport.

        Reads the packaged firmware and sends it to the bootloader via the
        configured UART/USART transport endpoint.

        Returns:
            True if transfer successful

        Raises:
            ValueError: If package output path or transport protocol is missing/invalid
            socket.error: If transport connection fails
        """
        pkg = self.config["package"]
        output = pkg["output"].get("path")

        if output is None:
            raise ValueError("Missing package output path in configuration")

        # Read packaged firmware from output file
        self.io_bin.read_path = Path(output)
        payload = self.io_bin.read_bin()

        # Get transport configuration
        transport = self.config["transport"]
        protocol = transport["protocol"]
        host = transport["host"]
        port = transport["port"]

        # Initialize transport and send package
        if protocol in ("usart", "uart"):
            usart = USARTRenode(host, port)

            usart.init()
            usart.sendchunks(payload)
            usart.close()

            self.io_bin.read_path = None
            return True

        raise ValueError(f"Unsupported protocol: {protocol}")

    def deploy(self) -> bool:
        """
        Package firmware and immediately transfer to bootloader.

        Convenience command that combines package() and transfer() operations
        into a single workflow for typical development scenarios.

        Returns:
            True if both package and transfer successful

        Raises:
            ValueError: If configuration or files are missing
            FileNotFoundError: If payload file not found
        """
        if self.package():
            return self.transfer()

        return False


def main() -> None:
    """
    Main entry point for xfer CLI.

    Parses arguments, loads configuration, and dispatches to appropriate
    command handler. Provides user-friendly error messages for common failures.
    """
    try:
        args = parse()

        config_path = Path(args.config)

        io_config = IO_Config(config_path)
        config = io_config.read_config()

        if not config:
            raise ValueError("No configurations found")

        commands = Commands(config, io_config)

        # Dispatch to command handler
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