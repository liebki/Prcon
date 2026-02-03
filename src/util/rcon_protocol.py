"""RCON protocol packet creation and parsing."""

import struct


def create_packet(request_id, command_type, command_str):
    """Create an RCON packet with proper formatting."""
    command_bytes = command_str.encode('utf8') + b'\x00'
    packet_body = struct.pack('<I', request_id) + struct.pack('<I', command_type) + command_bytes

    packet_size = struct.pack('<I', len(packet_body))
    return packet_size + packet_body


def parse_response(data):
    """Parse RCON response packet."""
    if len(data) < 12:
        return None
    packet_size = struct.unpack('<I', data[0:4])[0]
    request_id = struct.unpack('<I', data[4:8])[0]

    response_type = struct.unpack('<I', data[8:12])[0]
    response_str = data[12:-1].decode('utf8', errors='ignore')

    return response_str
