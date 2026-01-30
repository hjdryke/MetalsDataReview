import csv
import pandas
import numpy as np
from constants import ANALYTE_LIST, FORMATTED_FILE_LOCATION, ELEM_SYMBOL_REVERSE_OFFSET, ROW_NUMBER_OFFSET, YELLOW_FILL, RED_FILL, ORANGE_FILL, GREEN_FILL, PURPLE_FILL, ISTD



def formatInputFile(inputFile): # function declaration for formatting the input file
    
    formattedFile = open(FORMATTED_FILE_LOCATION, "w") # create file object at the location defined above

    inputReader = csv.reader(inputFile) # create a reader object to read our input file
    inputCSVLists = [] # initially declare an empty list, intended to receive lists from the reader object that represent rows in the input file
    for row in inputReader: # for loop iterating over all rows in the input file reader object
        inputCSVLists.append(row) # append each row in the input file into our list of lists object

    topHeaderRow = inputCSVLists[0] # pull out the row that contains the names of each test applied
    columnNameRow = inputCSVLists[1] # pull out the row that contains the names of the columns in the  input report

    newColumnHeaderRow = [] # declare an empty list, intended to receive the formatted column names 
    for idx in range(8, len(topHeaderRow)-1): # iterate over a range of numbers, starting at the index of the first test listed in topHeaderRow
        if (idx % 2 == 1): # if index is odd, skip this cell
            continue # because test names are only listed in even-numbered elements of the topHeaderRow
        concColumnHeader = columnNameRow[idx] + ' ' + topHeaderRow[idx] # create new column name for Conc. column, with the test name appended to the end
        cpsColumnHeader = columnNameRow[idx+1] + ' ' + topHeaderRow[idx] # create new column name for CPS column, with the test name appended to the end
        concColumnHeader = concColumnHeader.replace("Conc. [ ppb ] ", "")
        newColumnHeaderRow += [concColumnHeader, cpsColumnHeader] # add the new column names to the list of new column names

    newColumnHeaderRow = columnNameRow[:7] + [''] + newColumnHeaderRow # Add the column names that are not related to test performed back to the front of the list of column names

    formattedFileRowList = [newColumnHeaderRow.copy()] # Create a new list of lists to represent the formatted file, and make the first element the list of formatted column names
    formattedFileRowList += inputCSVLists[2:] # Add all data rows from the original input file under the formatted column names

    writer = csv.writer(formattedFile) # create a writer object to write formatted file in CSV format
    writer.writerows(formattedFileRowList) # tell the writer to write the formatted row list to the formatted file
    formattedFile.close() # close the formatted file so we avoid a memory leak

def renameCommentCol(inputDataFrame):
    rename_map = {'Unnamed: 7': 'Comment'}
    return inputDataFrame.rename(columns=rename_map)

def removeCPSColumns(inputDataFrame):
    pattern = 'CPS'
    colsToRemove = inputDataFrame.filter(regex=pattern).columns.tolist()
    inputDataFrame.drop(columns=colsToRemove, inplace=True)
    return inputDataFrame

def removeRinseRows(inputDataFrame):
    pattern = 'RINSE'
    rowsToDrop = inputDataFrame[inputDataFrame["Sample Name"] == pattern].index
    inputDataFrame.drop(rowsToDrop, inplace=True)
    return inputDataFrame

def getAnalyteFromColumnName(column_name):
    name_pieces = column_name.split(" ")
    if len(name_pieces) < ELEM_SYMBOL_REVERSE_OFFSET:
        return
    
    elem_symbol = name_pieces[ELEM_SYMBOL_REVERSE_OFFSET*(-1)]
    analyte_list = [a for a in ANALYTE_LIST if a.element_symbol == elem_symbol]
    if not len(analyte_list):
        return
    return analyte_list[0]

def getAnalyteFromISTDColumnName(column_name):
    name_pieces = column_name.split(" ")
    for p in name_pieces:
        try:
            istd = ISTD(p)
            return p
        except:
            continue

def removeUncalibratedColumns(df, calibration_list):
    calibrated_analytes = [a.analyte for a in calibration_list]
    # cols_to_drop = ["index", "Rjct", "Unnamed: 0", "Acq. Date-Time", "Level"]
    cols_to_drop = []
    column_names = df.columns.tolist()
    for col in column_names:
        col_pieces = col.split(" ")
        if len(col_pieces) < ELEM_SYMBOL_REVERSE_OFFSET:
            continue
        if "ISTD" in col_pieces:
            continue
        if "Hg" in col_pieces or "Li" in col_pieces or "206" in col_pieces or "207" in col_pieces:
            cols_to_drop.append(col)
        
        analyte = getAnalyteFromColumnName(col)
        if not analyte:
            continue
        if analyte not in calibrated_analytes:
            cols_to_drop.append(col)

    return df.drop(cols_to_drop, axis=1)

def convertColNumberToLetter(num):
    f = lambda x:"" if x==0 else f((x-1)//26)+chr((x-1)%26+ord("A"))
    return f(num)

def formatInternalStandardsVals(df, ws, calibrated_analytes):
    failing_samples = {}
    cal_analytes = [a.analyte.default_ISTD.value for a in calibrated_analytes]
    for idx, row in df.iterrows():
        row_num = row.name + ROW_NUMBER_OFFSET
        column_counter = 0
        for column_name, c in row.items():
            column_counter += 1
            column = convertColNumberToLetter(column_counter)
            sample_name = ws[f'H{row_num}'].value
            ws_cell = f"{column}{row_num}"
            cell_value = ws[ws_cell].value
            if "ISTD" not in column_name:
                continue
            if cell_value == np.nan:
                continue
            if cell_value == None:
                continue

            if float(cell_value) > 70.0 and float(cell_value) < 130.0:
                ws[ws_cell].fill = GREEN_FILL
            else:
                ws[ws_cell].fill = RED_FILL
                analyte = getAnalyteFromISTDColumnName(column_name)
                if analyte in cal_analytes:
                    if sample_name not in failing_samples.keys():
                        failing_samples[sample_name] = [analyte]
                    else:
                        failing_samples[sample_name].append(analyte)
    return failing_samples

def associateAnalytesToISTDGasMode(df, ws):
    ws.insert_rows(idx=2)
    column_names = df.columns.tolist()
    analytes_tested = getAnalytesTested(df)
    counter = 0
    for col in column_names:
        counter += 1
        column = convertColNumberToLetter(counter)
        ws_cell = f"{column}2"
        col_pieces = col.split(" ")
        if len(col_pieces) < ELEM_SYMBOL_REVERSE_OFFSET:
            continue
        if "ISTD" in col_pieces:
            col_gas_mode = col_pieces[-2]
            col_istd = col_pieces[-7]
            elem_list = []
            for analyte in analytes_tested:
                if analyte.default_ISTD.value == col_istd and analyte.gas_mode.value == col_gas_mode:
                    elem_list.append(analyte.element_symbol)
            ws[ws_cell] = ", ".join(elem_list)
            new_col_name = col.replace("ISTD Recovery % ", "")
            column_header_cell = f"{column}1"
            ws[column_header_cell] = new_col_name

        analyte = getAnalyteFromColumnName(col)
        if not analyte:
            continue
        
        ws[ws_cell] = f"{analyte.default_ISTD.value}, {analyte.gas_mode.value}"

def getAnalytesTested(df):
    analytes_tested = []
    column_names = df.columns.tolist()
    for col in column_names:
        col_pieces = col.split(" ")
        if len(col_pieces) < ELEM_SYMBOL_REVERSE_OFFSET:
            continue
        else:
            analyte = getAnalyteFromColumnName(col)
            if not analyte:
                continue
            analytes_tested.append(analyte)
    return analytes_tested

def formatFailingTests(df, ws, calibration_list):
    comment_col = 'I'
    sample_name_col = 'H'
    failing_samples = {}
    for idx, row in df.iterrows():
        row_number = idx + 3
        col_counter = 0
        sample_name_cell = f"{sample_name_col}{row_number}"
        sample_name = ws[sample_name_cell].value
        comment_cell = f"{comment_col}{row_number}"
        comment_value = ws[comment_cell].value
        isWater = False
        if comment_value != None and len(comment_value) > 0:
            isWater = (comment_value[0] == 'W') | (comment_value[0] == 'w')
        for column_name, cell_value in row.items():
            col_counter += 1
            col = convertColNumberToLetter(col_counter)
            ws_cell = f"{col}{row_number}"
            col_pieces = column_name.split(" ")
            if len(col_pieces) < ELEM_SYMBOL_REVERSE_OFFSET:
                continue
            if "ISTD" in col_pieces:
                continue
            if cell_value == np.nan:
                continue
            analyte = getAnalyteFromColumnName(column_name)
            if not analyte:
                continue
            calibrated_analyte = [a for a in calibration_list if a.analyte.element_symbol == analyte.element_symbol][0]
            comparison_conc = max(calibrated_analyte.calibration_range)
            test_value = float(cell_value)
            if test_value > comparison_conc:
                ws[ws_cell].fill = PURPLE_FILL
                if sample_name not in failing_samples.keys():
                    failing_samples[sample_name] = [analyte.element_symbol]
                else:
                    failing_samples[sample_name].append(analyte.element_symbol)
            if isWater and test_value > analyte.ccb_water and test_value < min(calibrated_analyte.calibration_range):
                ws[ws_cell].fill = ORANGE_FILL
            if not isWater and test_value > analyte.ccb_soil and test_value < min(calibrated_analyte.calibration_range):
                ws[ws_cell].fill = ORANGE_FILL
    return failing_samples

def formatICVCCVCCBForColumn(df, ws, column, icv_ccv_indices, ccb_indices):
    failing_ccv_samples = processICVCCVRow(df=df, ws=ws, column=column, icv_ccv_indices=icv_ccv_indices)
    failing_ccb_samples = processCCBRow(df=df, ws=ws, column=column, rows=ccb_indices)
    total_failing_samples = failing_ccv_samples.copy()

    for sample, ls in failing_ccb_samples.items():
        if sample in total_failing_samples.keys():
            for a in ls:
                if a not in total_failing_samples[sample]:
                    total_failing_samples[sample].append(a)
        else:
            total_failing_samples[sample] = ls
    return total_failing_samples


def formatICVCCVCCB(df, ws):
    # get analyte columns
    analyte_cols = []
    for idx, el in enumerate(df.columns.tolist()):
        if el.split()[0].isnumeric():
            analyte_cols.append(el)
        if "ISTD" in el:
            break

    # Get ICV CCV CCB row indices
    ccv_icv_rows = df.loc[(df["Type"] == "CCV") | (df["Type"] == "ICV")]
    ccv_icv_indices = ccv_icv_rows.index.tolist()

    ccb_rows = df.loc[df["Type"] == "CCB"]
    ccb_indices = ccb_rows.index.tolist()
    
    # call forColumn function on each
    failing_samples = {}
    for col in analyte_cols:
        col_failing = formatICVCCVCCBForColumn(df, ws, col, ccv_icv_indices, ccb_indices)
        for sample, ls in col_failing.items():
            if sample in failing_samples.keys():
                for a in ls:
                    if a not in failing_samples[sample]:
                        failing_samples[sample].append(a)
            else:
                failing_samples[sample] = ls
    return failing_samples


def processICVCCVRow(df, ws, column, icv_ccv_indices):
    analyte = getAnalyteFromColumnName(column)
    failing_samples = {}
    if not analyte:
        return
    lower_bound = analyte.concentration_range.value[5] * 0.9
    upper_bound = analyte.concentration_range.value[5] * 1.1

    closest_success = 3
    last_row_result = True

    for idx in icv_ccv_indices:
        idx = idx + 3
        col_number = df.columns.get_loc(column) + 1
        col = convertColNumberToLetter(col_number)
        ws_cell = f"{col}{idx}"

        cell_value = ws[ws_cell].value
        if cell_value == np.nan:
            continue

        test_value = float(cell_value)
        
        if test_value > lower_bound and test_value < upper_bound:
            ws[ws_cell].fill = YELLOW_FILL

            if not last_row_result:
                for i in range(closest_success + 1, idx):
                    fail_cell = f"{col}{i}"
                    ws[fail_cell].fill = RED_FILL
                    sample_cell = f'H{i}'
                    sample_name = ws[sample_cell].value
                    if sample_name not in failing_samples.keys():
                        failing_samples[sample_name] = [analyte.element_symbol]
                    else:
                        failing_samples[sample_name].append(analyte.element_symbol)
                

            closest_success = idx
            last_row_result = True
        else:
            ws[ws_cell].fill = RED_FILL
            last_row_result = False
    return failing_samples

def processCCBRow(df, ws, column, rows):
    failing_samples = {}
    closest_success = 3
    last_row_result = True

    for idx in rows:
        idx = idx + 3
        col_number = df.columns.get_loc(column) + 1
        col = convertColNumberToLetter(col_number)
        ws_cell = f"{col}{idx}"
        cell_value = ws[ws_cell].value

        if len(column.split(" ")) < ELEM_SYMBOL_REVERSE_OFFSET:
            continue
        if cell_value == np.nan:
            continue

        analyte = getAnalyteFromColumnName(column)
        if not analyte:
            continue
        test_value = float(cell_value)
        if test_value < analyte.ccb_water and test_value < analyte.ccb_soil:
            ws[ws_cell].fill = YELLOW_FILL
            closest_success = idx
            last_row_result = True
        elif test_value > analyte.ccb_water and test_value > analyte.ccb_soil:
            ws[ws_cell].fill = RED_FILL
            for i in range(closest_success, idx):
                fail_cell = f"{col}{i}"
                ws[fail_cell].fill = RED_FILL
                sample_cell = f'H{i}'
                sample_name = ws[sample_cell].value
                if sample_name not in failing_samples.keys():
                    failing_samples[sample_name] = [analyte.element_symbol]
                else:
                    failing_samples[sample_name].append(analyte.elem_symbol)
        elif test_value > analyte.ccb_soil:
            ws[ws_cell].fill = ORANGE_FILL
            for i in range(closest_success, idx):
                fail_cell = f"{col}{i}"
                ws[fail_cell].fill = RED_FILL
                sample_cell = f'H{i}'
                sample_name = ws[sample_cell].value
                if sample_name not in failing_samples.keys():
                    failing_samples[sample_name] = [analyte.element_symbol]
                else:
                    failing_samples[sample_name].append(analyte.elem_symbol)
    return failing_samples
