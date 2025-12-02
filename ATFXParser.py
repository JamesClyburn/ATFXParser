from lxml import etree
import xmltodict
import pathlib
import PathConstants as C
from CISignal import CISignal
from NVHSubmatrix import NVHSubmatrix
from NVHLocalColumn import NVHLocalColumn, LocalColumnValue


class ATFXParser:
    EMPTY_DICT = {}
    EMPTY_LIST = []

    def __init__(self, path):
        self.path = pathlib.Path(path)

    def traverse_path(self, path, start):
        ret = start
        for point in path:
            if point not in ret:
                return False, ret
            ret = ret[point]
        return True, ret

    def parse(self):
        tree = etree.parse(self.path)
        atfxTree = xmltodict.parse(etree.tostring(tree))

        file_components_path = [C.ATFX_FILE, C.FILES, C.COMPONENT]

        file_components = []

        if (ret := self.traverse_path(file_components_path, atfxTree)) and ret[0]:
            # Receive list of components
            tree = list(ret[1])
            for file_component in tree:
                file_name = file_component.get(C.FILE_NAME, '')
                if file_name == '':
                    continue
                with open(file_name, 'rb') as dat_file:
                    file_components.append(ATFXFileComponent(
                        file_component.get(C.IDENTIFIER, ''),
                        file_component.get(C.FILE_NAME, ''),
                        dat_file.read())
                    )

        instance_data_path = [C.ATFX_FILE, C.INSTANCE_DATA]

        submatrices = []
        local_columns = []
        if (ret := self.traverse_path(instance_data_path, atfxTree)) and ret[0]:
            tree = dict(ret[1])

            # Create Submatrices
            for key in tree.get(C.NVH_SUBMATRIX, self.EMPTY_DICT):
                submatrices.append(NVHSubmatrix(
                    key.get(C.ID, 'NO_ID'),
                    key.get(C.NAME, 'NO_NAME'),
                    key.get(C.NUMBER_OF_ROWS, 0),
                    key.get(C.FRAME_COUNT, 0),
                    key.get(C.MEASUREMENT, ''),
                    key.get(C.LOCAL_COLUMNS, '').split(' '))
                )

            # Create Local Columns
            for key in tree.get(C.NVH_LOCAL_COLUMNS, self.EMPTY_DICT):
                component_dict = key.get(C.VALUES, self.EMPTY_DICT).get(C.COMPONENT, self.EMPTY_DICT)
                local_columns.append(NVHLocalColumn(
                    key.get(C.ID, 'NO_ID'),
                    key.get(C.NAME, 'NO_NAME'),
                    key.get(C.GLOBAL_FLAG, 0),
                    key.get(C.INDEPENDENT, '0'),
                    key.get(C.MAXIMUM, 0),
                    key.get(C.MINIMUM, 0),
                    key.get(C.SEQUENCE_REPRESENTATION, ''),
                    key.get(C.GENERATION_PARAMTERS, '').split(' '),
                    LocalColumnValue(
                        LocalColumnValue.Component(
                            component_dict.get(C.IDENTIFIER, ''),
                            component_dict.get(C.DATATYPE, ''),
                            component_dict.get(C.LENGTH, ''),
                            component_dict.get(C.INI_OFFSET, ''),
                            component_dict.get(C.BLOCK_SIZE, ''),
                            component_dict.get(C.VAL_PER_BLOCK, ''),
                            component_dict.get(C.VAL_OFFSETS, ''))
                    ),
                    key.get(C.MEA_QUANTITY, ''),
                    key.get(C.SUBMATRIX, ''),
                    key.get(C.AXIS_TYPE, ''))
                )

        return ATFXModel(self.path, file_components, submatrices, local_columns)


class ATFXModel:
    def gen_signals(self):
        x_columns = [lc for lc in self.local_columns if lc.independent == '1']
        for x_local_column in x_columns:
            submatrix = None
            for sb in self.submatrices:
                if x_local_column.id in sb.local_columns:
                    submatrix = sb
                    break

            submatrix_local_columns = []
            for id in submatrix.local_columns:
                for local_column in self.local_columns:
                    if local_column.id == id:
                        submatrix_local_columns.append(local_column)

            y_columns = [lc for lc in submatrix_local_columns if lc.independent == '0']

            for y_local_column in y_columns:
                file_component = None
                for fc in self.file_components:
                    if fc.identifier == y_local_column.values.component.identifier:
                        file_component = fc
                        break

                self.signals.append(
                    CISignal(file_component.data,
                             int(y_local_column.values.component.initial_offset),
                             int(y_local_column.values.component.length),
                             y_local_column.values.component.datatype,
                             int(y_local_column.values.component.block_size),
                             int(y_local_column.values.component.value_per_block),
                             x_local_column,
                             y_local_column
                             ))

    def __init__(self, atfx_path, file_components, submatrices, local_columns):
        self.atfx_path = atfx_path
        self.file_components = file_components
        self.submatrices = submatrices
        self.local_columns = local_columns
        self.signals = []
        self.gen_signals()


class ATFXFileComponent:
    def __init__(self, identifier, path, data):
        self.identifier = identifier
        self.path = path
        self.data = data
