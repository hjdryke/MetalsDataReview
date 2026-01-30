from enum import Enum
from openpyxl.styles import PatternFill

FORMATTED_FILE_LOCATION = "./python/FormattedTempCSV.csv"
ELEM_SYMBOL_REVERSE_OFFSET = 6
ROW_NUMBER_OFFSET = 3

YELLOW_FILL = PatternFill(start_color="EDDF80", end_color="EDDF80", fill_type="solid")
RED_FILL = PatternFill(start_color="E36662", end_color="E36662", fill_type="solid")
ORANGE_FILL = PatternFill(start_color="F5AB5D", end_color="F5AB5D", fill_type="solid")
GREEN_FILL = PatternFill(start_color="D0F9D0", end_color="D0F9D0", fill_type="solid")
PURPLE_FILL = PatternFill(start_color="A98DF7", end_color="A98DF7", fill_type="solid")

# Common lists of elements to request
METALS_915 = ["Ni", "Cu", "Zn", "As", "Se", "Ag", "Cd", "Ba", "Pb"]
TOTAL_METALS = ["Cr", "Cd", "As", "Se", "Ag", "Ba"]

# Common ranges
HIGH_VALUES_RANGE = [1, 10, 50, 100, 500, 1000, 5000, 10000, 50000]
MID_VALUES_RANGE = [0.1, 1, 5, 10, 50, 100, 500, 1000, 5000]
LOW_VALUES_RANGE = [0.01, 0.1, 0.5, 1, 5, 10, 50, 100, 500]

# Map element to concentration range
# ELEMENT_CONCENTRATION_MAP = {
#     "Be": LOW_VALUES_RANGE,
#     "B": LOW_VALUES_RANGE,
#     "Na": HIGH_VALUES_RANGE,
#     "Mg": HIGH_VALUES_RANGE,
#     "Al": HIGH_VALUES_RANGE,
#     "K": HIGH_VALUES_RANGE,
#     "Ca": HIGH_VALUES_RANGE,
#     "Ti": LOW_VALUES_RANGE,
#     "V": LOW_VALUES_RANGE,
#     "Cr": LOW_VALUES_RANGE,
#     "Mn": LOW_VALUES_RANGE,
#     "Fe": HIGH_VALUES_RANGE,
#     "Co": LOW_VALUES_RANGE,
#     "Ni": LOW_VALUES_RANGE,
#     "Cu": MID_VALUES_RANGE,
#     "Zn": MID_VALUES_RANGE,
#     "As": LOW_VALUES_RANGE,
#     "Se": LOW_VALUES_RANGE,
#     "Sr": MID_VALUES_RANGE,
#     "Mo": LOW_VALUES_RANGE,
#     "Ag": LOW_VALUES_RANGE,
#     "Cd": LOW_VALUES_RANGE,
#     "Sn": LOW_VALUES_RANGE,
#     "Sb": LOW_VALUES_RANGE,
#     "Ba": HIGH_VALUES_RANGE,
#     "Tl": LOW_VALUES_RANGE,
#     "Pb": LOW_VALUES_RANGE,
#     "Th": LOW_VALUES_RANGE,
#     "U": LOW_VALUES_RANGE,
# }

class ConcentrationRanges(Enum):
    HIGH_VALUES_RANGE = [1, 10, 50, 100, 500, 1000, 5000, 10000, 50000]
    MID_VALUES_RANGE = [0.1, 1, 5, 10, 50, 100, 500, 1000, 5000]
    LOW_VALUES_RANGE = [0.01, 0.1, 0.5, 1, 5, 10, 50, 100, 500]

class ISTD(Enum):
    Li = 'Li'
    Sc = 'Sc'
    Ge = 'Ge'
    Y = 'Y'
    In = 'In'
    Tb = 'Tb'
    Bi = 'Bi'

class GasModes(Enum):
    H2 = 'H2'
    He = 'He'

class Analyte:
    element_symbol: str
    concentration_range: ConcentrationRanges
    default_ISTD: ISTD
    gas_mode: GasModes
    ccb_water: float
    ccb_soil: float

    def __init__(self, element_symbol, concentration_range, istd, gas_mode, ccb_water, ccb_soil):
        self.element_symbol = element_symbol
        self.concentration_range = concentration_range
        self.default_ISTD = istd
        self.gas_mode = gas_mode    
        self.ccb_water = ccb_water
        self.ccb_soil = ccb_soil

    def setISTD(self, updated_istd):
        self.default_ISTD = updated_istd

class CalibratedAnalyte:
    analyte: Analyte
    calibration_range: list

    def __init__(self, analyte, cal_range):
        self.analyte = analyte
        self.calibration_range = cal_range

ANALYTE_LIST = [
    Analyte("Be", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.Li, GasModes.H2, 1, 10),
    Analyte("B", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.Li, GasModes.H2, 10, 1000),
    Analyte("Na", ConcentrationRanges.HIGH_VALUES_RANGE, ISTD.Li, GasModes.H2, 100, 10),
    Analyte("Mg", ConcentrationRanges.HIGH_VALUES_RANGE, ISTD.Li, GasModes.H2, 10, 1),
    Analyte("Al", ConcentrationRanges.HIGH_VALUES_RANGE, ISTD.Li, GasModes.H2, 10, 1000),
    Analyte("K", ConcentrationRanges.HIGH_VALUES_RANGE, ISTD.Li, GasModes.H2, 100, 10), 
    Analyte("Ca", ConcentrationRanges.HIGH_VALUES_RANGE, ISTD.Li, GasModes.H2, 100, 10),
    Analyte("Ti", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.Sc, GasModes.He, 1, 100),
    Analyte( "V", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.Sc, GasModes.He, 1, 100),
    Analyte( "Cr", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.Sc, GasModes.He, 0.5, 100),
    Analyte( "Mn", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.Sc, GasModes.He, 1, 10),
    Analyte("Fe", ConcentrationRanges.HIGH_VALUES_RANGE, ISTD.Ge,  GasModes.He, 10, 1000),
    Analyte("Co", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.Sc, GasModes.He, 0.1, 10),
    Analyte("Ni", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.Sc, GasModes.He, 1, 26),
    Analyte("Cu", ConcentrationRanges.MID_VALUES_RANGE, ISTD.Sc, GasModes.He, 1, 46),
    Analyte("Zn", ConcentrationRanges.MID_VALUES_RANGE, ISTD.Sc, GasModes.He, 5, 370),
    Analyte("As", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.Sc, GasModes.He, 0.1, 0.29),
    Analyte("Se", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.Sc,  GasModes.He, 0.1, 0.26),
    Analyte("Sr", ConcentrationRanges.MID_VALUES_RANGE, ISTD.Y, GasModes.He, 10, 100),
    Analyte("Mo", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.In,  GasModes.He, 0.1, 10),
    Analyte("Ag", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.In,  GasModes.He, 0.5, 0.8),
    Analyte("Cd", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.In, GasModes.He, 0.1, 0.38),
    Analyte("Sn", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.In, GasModes.He, 10, 100),
    Analyte("Sb", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.In, GasModes.He, 0.1, 10),
    Analyte("Ba", ConcentrationRanges.HIGH_VALUES_RANGE, ISTD.Tb, GasModes.He, 1, 82),
    Analyte("Tl", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.Bi, GasModes.He, 0.5, 10),
    Analyte("Pb", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.Bi, GasModes.He, 0.1, 10),
    Analyte("Th", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.Bi, GasModes.He, 0.1, 10),
    Analyte("U", ConcentrationRanges.LOW_VALUES_RANGE, ISTD.Bi, GasModes.He, 0.1, 10),
]

