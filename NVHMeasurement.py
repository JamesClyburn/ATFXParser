class NVHMeasurement:
    def __init__(self, id, name, start_time, end_time, test, measurement_quantities, submatrices, device, equipments):
        self.id = id
        self.name = name
        self.start_time = start_time
        self.end_time = end_time
        self.test = test
        self.measurement_quantities = measurement_quantities
        self.submatrices = submatrices
        self.device = device
        self.equipments = equipments
