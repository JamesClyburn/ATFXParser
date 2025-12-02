import struct

class CISignal:
    _COMPONENT_BASE_TYPES = {
        'ieeefloat4': ('f', 4),
        'ieeefloat8': ('d', 8),
        'dt_float': ('f', 4),
        'dt_double': ('d', 8),
        'dt_long': ('i', 4),
        'dt_ulong': ('I', 4),
        'dt_longlong': ('q', 8),
        'dt_ulonglong': ('Q', 8),
        'dt_short': ('h', 2),
        'dt_ushort': ('H', 2),
        'dt_char': ('b', 1),
        'dt_schar': ('b', 1),
        'dt_sbyte': ('b', 1),
        'dt_byte': ('B', 1),
        'dt_uchar': ('B', 1),
        'dt_bool': ('?', 1)
    }

    def component_format(self, token):
        lower = token.lower()
        endian = '<'
        if lower.endswith('_beo'):
            endian = '>'
            lower = lower[:-4]
        elif lower.endswith('_leo'):
            lower = lower[:-4]
        info = self._COMPONENT_BASE_TYPES.get(lower)
        if info is None:
            return None
        code, size = info
        return endian, code, size

    def get_data(self):
        fmt = self.component_format(self.token)
        if fmt is None:
            return []
        endian, code, size = fmt
        sample_size = size
        if code in ('i', 'I') and self.block_size == 2:
            code = 'h' if code == 'i' else 'H'
            sample_size = 2
        expected = self.count * sample_size

        if expected <= 0:
            return []

        data_copy = self.data
        data = data_copy[self.offset : self.offset + expected]

        if len(data) < expected:
            usable = (len(data) // sample_size) * sample_size
            data = data[:usable]
        if not data:
            return []
        unpack_fmt = endian + code
        values = [struct.unpack(unpack_fmt, data[i:i + sample_size])[0] for i in range(0, len(data), sample_size)]
        if code == '?':
            return [1.0 if v else 0.0 for v in values]
        return [float(v) for v in values]

    def __init__(self, data, offset, count, token, block_size, val_per_block, x_local_column, y_local_column):
        self.data = data
        self.offset = offset
        self.count = count
        self.token = token
        self.block_size = block_size
        self.val_per_block = val_per_block
        self.x_local_column = x_local_column
        self.y_local_column = y_local_column