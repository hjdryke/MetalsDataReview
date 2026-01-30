import pandas
from PySide6.QtWidgets import QMainWindow, QPushButton, QVBoxLayout, QHBoxLayout, QLabel, QCheckBox, QWidget, QLineEdit, QRadioButton, QButtonGroup
from PySide6.QtCore import QCoreApplication, QSize, Qt

from utils import formatInputFile, FORMATTED_FILE_LOCATION, removeCPSColumns, renameCommentCol, removeRinseRows, removeUncalibratedColumns, formatInternalStandardsVals, associateAnalytesToISTDGasMode, formatFailingTests, formatICVCCVCCB
from constants import ANALYTE_LIST, METALS_915, TOTAL_METALS, CalibratedAnalyte, ISTD
from openpyxl import load_workbook

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Metals Data Processor")
        self.setFixedSize(QSize(800, 600))

        centralWidget = QWidget()
        layout = QVBoxLayout()

        # Initial Widgets
        startLabel = QLabel('Enter the data input filename.')
        startLabel.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom)
        font = startLabel.font()
        font.setPointSize(20)
        startLabel.setFont(font)

        self.filenameInput = QLineEdit()
        self.filenameInput.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.inputFilename = ''

        enterButton = QPushButton('Enter')
        enterButton.clicked.connect(self.filenameInputOnClick)

        # Set the central widget of the Window.
        layout.addWidget(startLabel)
        layout.addWidget(self.filenameInput)
        layout.addWidget(enterButton)

        centralWidget.setLayout(layout)
        self.setCentralWidget(centralWidget)

    def close_program(self):
        QCoreApplication.instance().quit()

    def filenameInputOnClick(self):
        self.inputFilename = self.filenameInput.text()

        inputFile = open(f"./python/{self.inputFilename}")

        # Format the file for easier processing
        formatInputFile(inputFile) # Call function to format the input file and pass the inputFile object as the argument
        self.formattedDf = pandas.read_csv(FORMATTED_FILE_LOCATION) #create pandas dataframe from formatted CSV

        # Remove CPS Columns
        self.formattedDf = removeCPSColumns(self.formattedDf)

        # Remove all RINSE rows
        self.formattedDf = removeRinseRows(self.formattedDf)
        self.formattedDf = self.formattedDf.reset_index()
        
        # rename Comment column
        self.formattedDf = renameCommentCol(self.formattedDf)

        calLabel = QLabel("Enter file name to use previous calibration. Leave empty to set new calibration.")
        calLabel.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom)
        font = calLabel.font()
        font.setPointSize(16)
        calLabel.setFont(font)
        self.calFilenameInput = QLineEdit()
        self.calFilenameInput.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)


        enterButton = QPushButton('Enter')
        enterButton.clicked.connect(self.handleCalFileInputClick)

        # Set the central widget of the Window.
        centralWidget = QWidget()
        layout = QVBoxLayout()
        layout.addWidget(calLabel)
        layout.addWidget(self.calFilenameInput)
        layout.addWidget(enterButton)

        centralWidget.setLayout(layout)
        self.setCentralWidget(centralWidget)

    def handleCalFileInputClick(self):
        calFilename = self.calFilenameInput.text()
        self.usingPreviousCalibration = False
        if len(calFilename) > 0:
            self.usingPreviousCalibration = True
            cal_wb = load_workbook(f'./python/{calFilename}')
            cal_ws = cal_wb["Calibration Ranges"]
            self.calibratedAnalytes = []
            row_num = 2
            analyte_symbol = cal_ws[f'A{row_num}'].value
            while analyte_symbol is not None:
                calibration = cal_ws[f'B{row_num}'].value
                analyte = [a for a in ANALYTE_LIST if a.element_symbol == analyte_symbol][0]
                cal_range = calibration.split(',')
                cal_list = []
                for c in cal_range:
                    cal_list.append(float(c))
                cal_analyte = CalibratedAnalyte(analyte, cal_list)
                self.calibratedAnalytes.append(cal_analyte)
                row_num += 1
                analyte_symbol = cal_ws[f'A{row_num}'].value
            self.getISTDsToUpdate()
        else:
            # Set up new layout for user calibration input
            self.chex915 = QCheckBox('915')
            self.chexTotalMetals = QCheckBox('Total Metals')
            self.chexBe = QCheckBox('Be')
            self.chexB = QCheckBox('B')
            self.chexNa = QCheckBox('Na')
            self.chexMg = QCheckBox('Mg')
            self.chexAl = QCheckBox('Al')
            self.chexK = QCheckBox('K')
            self.chexCa = QCheckBox('Ca')
            self.chexTi = QCheckBox('Ti')
            self.chexV = QCheckBox('V')
            self.chexCr = QCheckBox('Cr')
            self.chexMn = QCheckBox('Mn')
            self.chexFe = QCheckBox('Fe')
            self.chexCo = QCheckBox('Co')
            self.chexNi = QCheckBox('Ni')
            self.chexCu = QCheckBox('Cu')
            self.chexZn = QCheckBox('Zn')
            self.chexAs = QCheckBox('As')
            self.chexSe = QCheckBox('Se')
            self.chexSr = QCheckBox('Sr')
            self.chexMo = QCheckBox('Mo')
            self.chexAg = QCheckBox('Ag')
            self.chexCd = QCheckBox('Cd')
            self.chexSn = QCheckBox('Sn')
            self.chexSb = QCheckBox('Sb')
            self.chexBa = QCheckBox('Ba')
            self.chexTl = QCheckBox('Tl')
            self.chexPb = QCheckBox('Pb')
            self.chexTh = QCheckBox('Th')
            self.chexU = QCheckBox('U')
            self.analyteChexList = [
                self.chex915,
                self.chexTotalMetals,
                self.chexBe,
                self.chexB,
                self.chexNa,
                self.chexMg,
                self.chexAl,
                self.chexK,
                self.chexCa,
                self.chexTi,
                self.chexV,
                self.chexCr,
                self.chexMn,
                self.chexFe,
                self.chexCo,
                self.chexNi,
                self.chexCu,
                self.chexZn,
                self.chexAs,
                self.chexSe,
                self.chexSr,
                self.chexMo,
                self.chexAg,
                self.chexCd,
                self.chexSn,
                self.chexSb,
                self.chexBa,
                self.chexTl,
                self.chexPb,
                self.chexTh,
                self.chexU,
            ]
            colOneList = [
                self.chex915,
                self.chexTotalMetals,
                self.chexBe,
                self.chexB,
                self.chexNa,
                self.chexMg,
                self.chexAl,
                self.chexK,
                self.chexCa,
                self.chexTi,
                self.chexV,
                self.chexCr,
                self.chexMn,
                self.chexFe,
                self.chexCo,
            ]
            colTwoList = [
                self.chexNi,
                self.chexCu,
                self.chexZn,
                self.chexAs,
                self.chexSe,
                self.chexSr,
                self.chexMo,
                self.chexAg,
                self.chexCd,
                self.chexSn,
                self.chexSb,
                self.chexBa,
                self.chexTl,
                self.chexPb,
                self.chexTh,
                self.chexU,
            ]

            leftLayout = QVBoxLayout()
            rightLayout = QVBoxLayout()

            for chex in colOneList:
                font = chex.font()
                font.setPointSize(18)
                chex.setFont(font)
                leftLayout.addWidget(chex)

            for chex in colTwoList:
                font = chex.font()
                font.setPointSize(18)
                chex.setFont(font)
                rightLayout.addWidget(chex)

            topLabel = QLabel("Select calibrated analytes (or none for all analytes):")
            topLabel.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignCenter)
            font = topLabel.font()
            font.setPointSize(20)
            topLabel.setFont(font)

            enterButton = QPushButton("Enter")
            enterButton.clicked.connect(self.calibratedAnalytesOnClick)

            centralWidget = QWidget()
            internalLayout = QHBoxLayout()
            layout = QVBoxLayout()
            layout.addWidget(topLabel)
            internalLayout.addLayout(leftLayout)
            internalLayout.addLayout(rightLayout)
            layout.addLayout(internalLayout)
            layout.addWidget(enterButton)
            centralWidget.setLayout(layout)
            self.setCentralWidget(centralWidget)

    def calibratedAnalytesOnClick(self):
        userSelections = []
        for chex in self.analyteChexList:
            if chex.isChecked():
                userSelections.append(chex.text())

        analyteList = []
        for analyte in userSelections:
            if analyte == "915":
                analyteList += [a for a in ANALYTE_LIST if a.element_symbol in METALS_915]
                continue
            if analyte == "Total Metals":
                analyteList += [a for a in ANALYTE_LIST if a.element_symbol in TOTAL_METALS]
                continue
            analyteList += [a for a in ANALYTE_LIST if a.element_symbol == analyte]
        if len(userSelections) < 1:
            analyteList = ANALYTE_LIST

        # de-dupe analytes
        self.analyteList = list(dict.fromkeys(analyteList))
        self.calibratedAnalytes = list()

        # set up first analyte cal range selection
        analyte = self.analyteList[0]
        analyteLabel = QLabel(f"Select excluded calibration points for {analyte.element_symbol}:")
        analyteLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = analyteLabel.font()
        font.setPointSize(30)
        analyteLabel.setFont(font)

        self.calChex0 = QCheckBox()
        self.calChex1 = QCheckBox()
        self.calChex2 = QCheckBox()
        self.calChex3 = QCheckBox()
        self.calChex4 = QCheckBox()
        self.calChex5 = QCheckBox()
        self.calChex6 = QCheckBox()
        self.calChex7 = QCheckBox()
        self.calChex8 = QCheckBox()

        self.chexList = [
            self.calChex0,
            self.calChex1,
            self.calChex2,
            self.calChex3,
            self.calChex4,
            self.calChex5,
            self.calChex6,
            self.calChex7,
            self.calChex8,
        ]
        for idx, x in enumerate(analyte.concentration_range.value):
            self.chexList[idx].setText(str(x))
        enterButton = QPushButton('Enter')
        enterButton.clicked.connect(lambda checked: self.getCalRangeForAnalyte(1))

        layout = QVBoxLayout()
        layout.addWidget(analyteLabel)
        internalLayout = QVBoxLayout()
        for chex in self.chexList:
            font = chex.font()
            font.setPointSize(18)
            chex.setFont(font)
            internalLayout.addWidget(chex)
        internalLayout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addLayout(internalLayout)
        layout.addWidget(enterButton)
        
        centralWidget = QWidget()
        centralWidget.setLayout(layout)
        self.setCentralWidget(centralWidget)


    def getCalRangeForAnalyte(self, idx):
        # recursive function to capture all analyte calibration selections

        # capture previous element's calibration after clicking "enter"
        calRange = [float(x.text()) for x in self.chexList if  not x.isChecked()]
        self.previousCal = [x.text() for x in self.chexList if  not x.isChecked()]
        self.calibratedAnalytes.append(CalibratedAnalyte(self.analyteList[idx-1], calRange))

        # base case (end recursion)
        if len(self.analyteList) <= len(self.calibratedAnalytes):
            self.getISTDsToUpdate()
            return
        
        analyte = self.analyteList[idx]
        analyteLabel = QLabel(f"Select excluded calibration points for {analyte.element_symbol}:")
        analyteLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = analyteLabel.font()
        font.setPointSize(25)
        analyteLabel.setFont(font)
        self.chexList = []
        for x in analyte.concentration_range.value:
            chex = QCheckBox(str(x))
            font = chex.font()
            font.setPointSize(20)
            chex.setFont(font)
            self.chexList.append(chex)

        

        enterButton = QPushButton('Enter')
        enterButton.clicked.connect(lambda checked: self.getCalRangeForAnalyte(idx + 1))

        layout = QVBoxLayout()
        layout.addWidget(analyteLabel)
        internalLayout = QVBoxLayout()
        for chex in self.chexList:
            font = chex.font()
            font.setPointSize(20)
            chex.setFont(font)
            internalLayout.addWidget(chex)
        internalLayout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addLayout(internalLayout)
        layout.addWidget(enterButton)
        
        centralWidget = QWidget()
        centralWidget.setLayout(layout)
        self.setCentralWidget(centralWidget)

    def getISTDsToUpdate(self):
        istdLabel = QLabel("Current ISTD Settings. Select settings to change:")
        istdLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = istdLabel.font()
        font.setPointSize(20)
        istdLabel.setFont(font)
        self.chexList = []
        for a in self.calibratedAnalytes:
            chexLabel = f"{a.analyte.element_symbol}: {a.analyte.default_ISTD.value}"
            chex = QCheckBox(chexLabel)
            font = chex.font()
            font.setPointSize(18)
            chex.setFont(font)
            self.chexList.append(chex)

        enterButton = QPushButton('Enter')
        enterButton.clicked.connect(lambda checked: self.handleISTDUpdateButton())

        layout = QVBoxLayout()
        layout.addWidget(istdLabel)
        internalLayout = QVBoxLayout()
        for chex in self.chexList:
            internalLayout.addWidget(chex)
        internalLayout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addLayout(internalLayout)
        layout.addWidget(enterButton)
        
        centralWidget = QWidget()
        centralWidget.setLayout(layout)
        self.setCentralWidget(centralWidget)

    def handleISTDUpdateButton(self):
        if len([i for i in self.chexList if i.isChecked()]) > 0:
            self.updateISTDs()
        self.applyCalibration()


    def updateISTDs(self):
        self.istdsToUpdate = [i.text().split(':')[0] for i in self.chexList if i.isChecked()]
        self.updatedISTDs = []
        
        istdLabel = QLabel(f"Select the ISTD to use for {self.istdsToUpdate[0]}:")
        istdLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = istdLabel.font()
        font.setPointSize(18)
        istdLabel.setFont(font)

        self.radioButtons = QButtonGroup()
        self.radioButtonsList = []
        for i in ISTD:
            istdButton = QRadioButton(i.value)
            font = istdButton.font()
            font.setPointSize(18)
            istdButton.setFont(font)
            self.radioButtons.addButton(istdButton)
            self.radioButtonsList.append(istdButton)

        enterButton = QPushButton('Enter')
        enterButton.clicked.connect(lambda checked: self.recursiveISTDUpdate(1))

        layout = QVBoxLayout()
        layout.addWidget(istdLabel)
        internalLayout = QVBoxLayout()
        for b in self.radioButtonsList:
            internalLayout.addWidget(b)
        internalLayout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addLayout(internalLayout)
        layout.addWidget(enterButton)
        
        centralWidget = QWidget()
        centralWidget.setLayout(layout)
        self.setCentralWidget(centralWidget)

    def recursiveISTDUpdate(self, idx):
        # perform ISTD update on calibrated analytes list
        analyteForUpdatedIstd = self.istdsToUpdate[idx - 1]
        updatedISTD = self.radioButtons.checkedButton().text()
        analyte = [a for a in self.calibratedAnalytes if a.analyte.element_symbol == analyteForUpdatedIstd][0].analyte
        analyte.setISTD(ISTD(updatedISTD))

        # base case
        if idx >= len(self.istdsToUpdate):
            self.applyCalibration()
            return

        istdLabel = QLabel(f"Select the ISTD to use for {self.istdsToUpdate[idx]}:")
        istdLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = istdLabel.font()
        font.setPointSize(18)
        istdLabel.setFont(font)

        self.radioButtons = QButtonGroup()
        self.radioButtonsList = []
        for i in ISTD:
            istdButton = QRadioButton(i.value)
            font = istdButton.font()
            font.setPointSize(18)
            istdButton.setFont(font)
            self.radioButtons.addButton(istdButton)
            self.radioButtonsList.append(istdButton)

        enterButton = QPushButton('Enter')
        enterButton.clicked.connect(lambda checked: self.recursiveISTDUpdate(idx + 1))

        layout = QVBoxLayout()
        layout.addWidget(istdLabel)
        internalLayout = QVBoxLayout()
        for b in self.radioButtonsList:
            internalLayout.addWidget(b)
        internalLayout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addLayout(internalLayout)
        layout.addWidget(enterButton)

        centralWidget = QWidget()
        centralWidget.setLayout(layout)
        self.setCentralWidget(centralWidget)
        

    def applyCalibration(self):
        # remove uncalibrated columns from results
        self.formattedDf = removeUncalibratedColumns(self.formattedDf, self.calibratedAnalytes)

        # create output xlsx document
        filename = self.inputFilename.split('.')[0]
        reviewDataFileName = './python/' + filename + '-ReviewData.xlsx'
        self.formattedDf.to_excel(reviewDataFileName, sheet_name='Review Data', index=False)
        xl_workbook = load_workbook(reviewDataFileName)
        ws = xl_workbook.active

        # For all ISTD, highlight under 70% or over 130% in red. Rest in green.
        istdFailingSamples = formatInternalStandardsVals(self.formattedDf, ws, self.calibratedAnalytes)
        xl_workbook.save(reviewDataFileName)

        # Denote internal standard assigned to each analyte, in row below column names
        associateAnalytesToISTDGasMode(df=self.formattedDf, ws=ws)
        ws.freeze_panes = 'D3'
        xl_workbook.save(reviewDataFileName)

        # Flag tests that are over calibration determined above
        # Highlight CCVs/CCBs in yellow if within range, red if outside of range
        failingICVCCVCCBSamples = formatICVCCVCCB(df=self.formattedDf, ws=ws)
        xl_workbook.save(reviewDataFileName)

        # Flag tests that fail given calibration ranges
        failingTestSamples = formatFailingTests(df=self.formattedDf, ws=ws, calibration_list=self.calibratedAnalytes)
        xl_workbook.save(reviewDataFileName)

        totalFailingSamples = failingICVCCVCCBSamples.copy()
        for sample, ls in failingTestSamples.items():
            if sample in totalFailingSamples.keys():
                for a in ls:
                    if a not in totalFailingSamples[sample]:
                        totalFailingSamples[sample].append(a)
            else:
                totalFailingSamples[sample] = ls

        rerun_map = {}
        for sample, ls in totalFailingSamples.items():
            rerun_map[sample] = [ls]
        for sample, a in istdFailingSamples.items():
            if sample in rerun_map.keys():
                rerun_map[sample].append(a)
            else:
                rerun_map[sample] = [[], a]
        
        # read input spreadsheet
        # per row, 
        #   get sample name
        #   check if water or soil
        #   determine which tests sample fails
        #   highlight accordingly

        # 1 review sheet of input sheet but highlighted CHECK
        # 1 rerun sheet
        #   col1 sample name
        #   col2 failing tests
        #   col3 whether it is over range, or under range but above reporting limit
        #       if under range but above reporting limit, indicate whether water or soil
        #   col4 if failed ISTD, which ISTDs it failed on
        xl_workbook.create_sheet(title="Rerun Log")
        rerun_ws = xl_workbook["Rerun Log"]
        rerun_ws['A1'].value = 'Sample Name'
        rerun_ws['B1'].value = 'Tests Failed'
        rerun_ws['C1'].value = 'ISTDs Failed'
        row_num = 2
        for sample, ls in rerun_map.items():
            rerun_ws[f'A{row_num}'].value = sample
            rerun_ws[f'B{row_num}'].value = ', '.join(set(ls[0]))
            if len(ls) > 1:
                if len(ls[1]) > 0:
                    rerun_ws[f'C{row_num}'].value = ', '.join(set(ls[1]))
            row_num += 1

        xl_workbook.create_sheet(title="Calibration Ranges")
        cal_ws = xl_workbook["Calibration Ranges"]
        cal_ws['A1'].value = 'Analyte'
        cal_ws['B1'].value = 'Calibration Range'
        row_num = 2
        for a in self.calibratedAnalytes:
            cal_ws[f'A{row_num}'].value = a.analyte.element_symbol
            cal = []
            for i in a.calibration_range:
                cal.append(str(i))
            cal_ws[f'b{row_num}'].value = ','.join(cal)
            row_num += 1
        xl_workbook.save(reviewDataFileName)

        xl_workbook.close()

        endLabel = QLabel("Data has been processed. Check your review sheet!")
        endLabel.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom)
        font = endLabel.font()
        font.setPointSize(20)
        endLabel.setFont(font)

        enterButton = QPushButton('End')
        enterButton.clicked.connect(self.close_program)

        # Set the central widget of the Window.
        centralWidget = QWidget()
        layout = QVBoxLayout()
        layout.addWidget(endLabel)
        layout.addWidget(enterButton)

        centralWidget.setLayout(layout)
        self.setCentralWidget(centralWidget)