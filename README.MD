# xfer — Bootloader Companion Tool

xfer is a lightweight host-side companion tool for packaging and transferring firmware to an embedded bootloader.

It is currently developed alongside my bootloader project and is intended to provide the PC-side workflow for testing and deploying firmware. The initial transport target is a UART/USART connection exposed through Renode, with the design leaving room for additional transports and features in the future.

The current goal is to keep xfer small, predictable, and easy to integrate into a firmware development workflow.

## Features

- Simple three-command workflow — `package`, `transfer`, or `deploy`
- Firmware packaging — Builds a bootloader-compatible package containing metadata and firmware payload
- Header & payload encoding — Handles package header construction and payload encoding
- Optional CRC — Adds CRC information for firmware integrity verification
- YAML configuration — Centralized configuration with per-command settings
- Renode-friendly transport — Supports the TCP-backed UART/USART connection used by the current Renode setup
- Minimal dependencies — Designed to remain portable across development machines and build servers

## Current Scope

xfer is currently scoped specifically around the companion bootloader project.

The intended workflow is:

```
Firmware binary
       │
       ▼
     xfer
   package
       │
       ▼
 Firmware package
       │
       ▼
     xfer
   transfer
       │
       ▼
 Bootloader
```

During development, the bootloader's UART/USART interface is exposed through Renode, allowing xfer to communicate with the simulated target over TCP.

The package format and transport interface are therefore currently designed around the needs of this bootloader rather than being a general-purpose firmware flashing standard.

The project may become more robust or gain additional protocols and transports in the future, but those are intentionally outside the current scope.

## Quick Start

### 1. Configure the connection

Create a `config.yml` describing the firmware package and bootloader transport:

```yaml
package:
  header:
    magic: "xfer"
    version: "1.0.0"
  payload:
    path: "firmware.bin"
  output:
    path: "firmware.pkg"
  byteorder: "little"
  crc:
    enabled: true

transport:
  protocol: "usart"
  host: "127.0.0.1"
  port: 1234
```

The transport configuration above assumes the bootloader's UART/USART interface is exposed by Renode through a TCP endpoint.

### 2. Package the firmware

```bash
python3 main.py package -c config.yml
```

This reads the raw firmware binary, constructs the bootloader-compatible header, optionally calculates the CRC, and writes the resulting package to `output.path`.

### 3. Transfer the firmware

```bash
python3 main.py transfer -c config.yml
```

This sends the packaged firmware to the bootloader using the configured transport.

### 4. Package and transfer in one step

```bash
python3 main.py deploy -c config.yml
```

`deploy` is equivalent to running `package` followed by `transfer`.

## Commands

### package

Packages the raw firmware binary for consumption by the bootloader.

```bash
python3 main.py package -c config.yml
```

Responsibilities include:

- Reading the firmware payload
- Constructing the package header
- Applying the configured byte order
- Calculating the optional CRC
- Writing the packaged firmware to the configured output path

### transfer

Transfers an existing firmware package to the bootloader.

```bash
python3 main.py transfer -c config.yml
```

The transport is configured separately from the package itself, allowing the packaging and transfer stages to remain independent.

### deploy

Packages the firmware and immediately transfers the resulting package.

```bash
python3 main.py deploy -c config.yml
```

This is the intended command for a normal development workflow.

## Configuration

Configuration is provided through YAML.

### package

Controls how the firmware package is constructed.

| Option | Description |
|--------|-------------|
| `header.magic` | Magic value used by the bootloader to recognize a package |
| `header.version` | Firmware/package version string |
| `payload.path` | Path to the raw firmware binary |
| `output.path` | Path where the packaged firmware is written |
| `byteorder` | Integer byte order: `little` or `big` |
| `crc.enabled` | Enables or disables CRC generation |

### transport

Controls how xfer connects to the bootloader.

| Option | Description |
|--------|-------------|
| `protocol` | Transport protocol, currently `usart` or `uart` |
| `host` | Address of the transport endpoint |
| `port` | TCP port used by the transport endpoint |

The current configuration is primarily intended for the Renode development environment, where the simulated UART/USART can be exposed through a TCP connection.

## Package Format

The package produced by xfer is the host-side representation of the firmware format expected by the bootloader.

At a high level, the package contains:

```
┌──────────────┐
│    Header    │
├──────────────┤
│   Payload    │
├──────────────┤
│ Optional CRC │
└──────────────┘
```

The header contains metadata required by the bootloader, while the payload contains the original firmware binary.

The exact package layout is intentionally kept aligned with the bootloader implementation and may evolve as the bootloader protocol develops.

## Build System Integration

`xfer` does not build firmware projects.

Firmware is built by the firmware project's own build system. `xfer` operates on the resulting binary specified by `package.payload.path` in `config.yml`.

For example:

```yaml
package:
  payload:
    path: "../GPIO_LED/build/led.bin"

```

## Requirements

The current development workflow requires:

- Python 3
- Renode for the simulated bootloader target
- A bootloader instance exposing its UART/USART interface through the configured transport

Additional Python dependencies, if any, should be documented as the project evolves.

## Troubleshooting

| Issue | Check |
|-------|-------|
| Config file cannot be loaded | Check the file path and permissions |
| Invalid YAML | Validate the YAML syntax |
| Missing payload | Check that `package.payload.path` points to the firmware binary |
| Package cannot be generated | Check the package configuration and output path |
| Connection fails | Check that Renode is running and the configured host/port matches the exposed UART/USART endpoint |
| Bootloader rejects package | Check the package format, magic value, version, byte order, and CRC configuration |
| Transfer fails | Check the transport configuration and make sure the bootloader is running and ready to receive |

## Future Scope

The current implementation intentionally focuses on the needs of the companion bootloader and Renode development workflow.

Possible future improvements include:

- Physical UART/serial transports
- Additional transport protocols
- More robust transfer/retry handling
- Improved transfer validation
- Expanded package metadata
- Additional firmware image/file formats
- Better error reporting and diagnostics
- More extensive configuration options
- Automated bootloader/device discovery

These are possibilities rather than requirements for the current project. The priority for now is keeping the tool small and reliable for the bootloader it was built to support.

## License

MIT. See LICENSE for details.