from typing import List
from typing import Optional

from pyanova_nano.proto import messages_pb2
from pyanova_nano.proto.messages_pb2 import IntegerValue
from pyanova_nano.types import ReadCommands
from pyanova_nano.types import WriteCommands


def encode_command(buffer: bytes, i: bool) -> bytes:
    result = [0]
    last_value = 0
    current_index = 1

    def reset_index(is_end: bool):
        nonlocal last_value
        nonlocal current_index
        result[last_value] = current_index
        last_value = len(result)
        if is_end:
            result.append(0)
        current_index = 1

    for u in range(len(buffer)):
        if buffer[u] == 0:
            reset_index(True)
        else:
            result.append(buffer[u])
            current_index += 1
            if current_index == 255:
                reset_index(True)
    reset_index(False)
    if i:
        result.append(0)
    return bytes(result)


def create_command_array(
    message_type: messages_pb2.ConfigDomainMessageType,
    value: Optional[IntegerValue] = None,
) -> bytes:
    command = [messages_pb2.DomainType.ANOVA_DOMAIN_ID_CONFIG, message_type]
    if value:
        command.extend(list(value.SerializeToString()))

    command = bytes(command)
    command = encode_command(command, True)

    return command


class FrameError(ValueError):
    """Raised when an encoded BLE frame is malformed."""


def decode_frame(raw_data: bytes | bytearray) -> Optional[tuple[bytes, int]]:
    """Decode one complete frame from the start of ``raw_data``.

    The wire format is a sequence of length-prefixed blocks. Each block starts
    with a nonzero length byte ``N`` followed by ``N - 1`` nonzero payload
    bytes. Consecutive blocks represent a zero byte between them, and a zero
    byte where the next block length would be terminates the frame.

    Returns ``(logical_frame, consumed_bytes)`` when a complete frame is
    present, or ``None`` if more data is needed. Raises ``FrameError`` if the
    buffer does not contain valid frame structure.
    """
    logical = bytearray()
    block_count = 0
    i = 0
    size = len(raw_data)

    while True:
        if i >= size:
            return None

        block_length = raw_data[i]
        i += 1

        if block_length == 0:
            if block_count == 0:
                raise FrameError("Frame contains no blocks")
            return bytes(logical), i

        payload_length = block_length - 1
        end = i + payload_length
        available = raw_data[i : min(end, size)]
        if 0 in available:
            raise FrameError("Zero byte inside frame block")
        if end > size:
            return None

        if block_count:
            logical.append(0)
        logical.extend(raw_data[i:end])
        block_count += 1
        i = end


def convert_buffer(raw_data: bytearray) -> List:
    """Decode a complete response frame into its protobuf payload."""
    decoded = decode_frame(raw_data)
    if decoded is None:
        raise FrameError("Incomplete frame")

    logical, consumed = decoded
    if consumed != len(raw_data):
        raise FrameError("Unexpected data after frame terminator")
    if len(logical) < 2:
        raise FrameError("Frame is missing domain and message type")

    return list(logical[2:])


COMMANDS_MAP = {
    ReadCommands.GetSensorValues: {
        "instruction": messages_pb2.ConfigDomainMessageType.GET_SENSORS,
        "handler": messages_pb2.SensorValueList,
    },
    ReadCommands.ReadTargetTemp: {
        "instruction": messages_pb2.ConfigDomainMessageType.GET_TEMP_SETPOINT,
        "handler": messages_pb2.IntegerValue,
    },
    ReadCommands.ReadTimer: {
        "instruction": messages_pb2.ConfigDomainMessageType.GET_COOKING_TIMER,
        "handler": messages_pb2.IntegerValue,
    },
    ReadCommands.GetFirmwareInfo: {
        "instruction": messages_pb2.ConfigDomainMessageType.GET_FIRMWARE_INFO,
        "handler": messages_pb2.FirmwareInfo,
    },
    ReadCommands.Start: {
        "instruction": messages_pb2.ConfigDomainMessageType.START_COOKING,
        "handler": messages_pb2.SensorValueList,
    },
    ReadCommands.Stop: {
        "instruction": messages_pb2.ConfigDomainMessageType.STOP_COOKING,
        "handler": messages_pb2.SensorValueList,
    },
    ReadCommands.ReadUnit: {
        "instruction": messages_pb2.ConfigDomainMessageType.GET_TEMP_UNITS,
        "handler": messages_pb2.IntegerValue,
    },
    ReadCommands.GetDeviceInfo: {
        "instruction": messages_pb2.ConfigDomainMessageType.GET_DEVICE_INFO,
        "handler": messages_pb2.IntegerValue,
    },
    WriteCommands.SetUnit: {
        "instruction": messages_pb2.ConfigDomainMessageType.SET_TEMP_UNITS,
        "handler": messages_pb2.IntegerValue,
    },
    WriteCommands.SetTemp: {
        "instruction": messages_pb2.ConfigDomainMessageType.SET_TEMP_SETPOINT,
        "handler": messages_pb2.IntegerValue,
    },
    WriteCommands.SetTimer: {
        "instruction": messages_pb2.ConfigDomainMessageType.SET_COOKING_TIMER,
        "handler": messages_pb2.IntegerValue,
    },
}
