# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
- Fix fragile BLE frame-completion detection by validating length-prefixed blocks and the explicit `0x00` frame terminator with the new `decode_frame()`; malformed frames now fail the command instead of completing it prematurely
- `pyanova_nano.commands.convert_buffer()` now requires a complete, structurally valid frame: it returns the same payload list for complete frames, and raises `FrameError` (a `ValueError` subclass) for incomplete frames, malformed blocks, missing headers, or trailing data instead of returning partial payloads containing `None` or silently accepting truncated frames
- Fail in-flight commands immediately with a `BleakError` when the device disconnects, instead of waiting for the read timeout
- Fix protobuf requirement to `>=7.35.1` to match the stubs generated with protobuf 7.35.1
- Prevent stale response data from corrupting subsequent commands after a timeout or write failure
- Fix command lock leak when a command is cancelled: `send_command` now holds `_command_lock` via `async with`, so `asyncio.CancelledError` can no longer leave the lock held
- Run `black`/`isort` format checks in CI via the new `hatch run lint:check` script

## [0.3.5] - 2026-10-10
- Bump to protobuf-7

## [0.3.4] - 2026-06-11
- Bump to bleak-3 (#30)

## [0.3.3] - 2026-04-02
- Fix incomplete sensor data after write commands (set_timer, set_target_temperature, set_unit)

## [0.3.2] - 2026-01-08
- Bump to bleak-2.

## [0.3.1] - 2025-10-18
- Fix Client.send_command does not return when using an esphome proxy (#21)

## [0.3.0] - 2025-08-22
- Update to bleak-1 and bleak-retry-connector-4
- Update to protobuf-6 
- Update minimum python version to 3.11 to reflect actual compatibility.

## [0.2.4] - 2025-06-20
- Fix AttributeError on ``PyAnova.get_status()`` (#17)
- Mock device in unittests (#2)
- Bump protobuf (#20)

## [0.2.3] - 2024-11-11
- Update to protobuf-5 (#15)

## [0.2.2] - 2024-10-03
- Fix incompatibility with ESPHome Bluetooth Proxies.
  
  Subscribe callback only once to 'read' characteristics.
  Avoid sharing result array and future across subsequent calls.
  
- Add debug log statements
- Retry connection attempt

## [0.2.1] - 2024-09-29
### Changed
- Fix BleakError raised on subsequent read commands on ``bleak-esphome`` backend.

## [0.2.0] - 2024-09-29

### Breaking
- ``PyAnova``: Removed `auto_reconnect` argument.

### Changed
- Add ``PyAnova.add_on_disconnect`` to subscribe callbacks to device going offline.
- Reduce timeouts and allow to override them.
- Improve thread safety while sending read commands and waiting for response.
- Add ``PyAnova.get_device_info()`` which always returns `3`.
- Implement subscription to polled sensor status updates.
- Improved connection logic.
- ``PyAnova.connect()``: Use device provided to `PyAnova.__init__()` and skip discovery.

## [0.1.0] - 2024-01-21
### Initial release
- Control and query the Anova Nano via BLE.
