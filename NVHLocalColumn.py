class NVHLocalColumn:
    def __init__(self, id, name, global_flag, independent, maximum, minimum, sequence_representation,
                 generation_parameters, values, measurement_quantity, submatrix, axis_type):
        self.id = id
        self.name = name
        self.global_flag = global_flag
        self.independent = independent
        self.maximum = maximum
        self.minimum = minimum
        self.sequence_representation = sequence_representation
        self.generation_parameters = generation_parameters
        self.values = values
        self.measurement_quantity = measurement_quantity
        self.submatrix = submatrix
        self.axis_type = axis_type


class LocalColumnValue:
    class Component:
        def __init__(self, identifier, datatype, length, inioffset, blocksize, valperblock, valoffsets):
            self.identifier = identifier
            self.datatype = datatype
            self.length = length
            self.initial_offset = inioffset
            self.block_size = blocksize
            self.value_per_block = valperblock
            self.value_offsets = valoffsets

    def __init__(self, component):
        self.component = component
