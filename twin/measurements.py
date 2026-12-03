from datetime import datetime
from math import sqrt, isfinite
from openpyxl import load_workbook
from .paths import DATA

def measurements(first, last):
    wb = load_workbook(DATA, read_only=True, data_only=True)
    try:
        ws = wb['Dados_10min_UT03247']
        if not 10 <= first <= last <= ws.max_row:
            raise ValueError('Intervalo de linhas inválido')
        for row, values in enumerate(ws.iter_rows(min_row=first,max_row=last,values_only=True), first):
            def phases(indices):
                result = {k: float(values[i]) for k,i in zip('ABC',indices)}
                if any(not isfinite(v) or v < 0 for v in result.values()):
                    raise ValueError(f'Medição inválida na linha {row}')
                return result
            yield {'case':row,'source_date':str(values[0]),'source_time':str(values[1]),
                   'tensao':phases((5,15,25)), 'corrente':phases((6,16,26))}
    finally:
        wb.close()

def densities(currents):
    return {k: currents[k]*sqrt(2)*factor/(180e-6) for k,factor in zip('ABC',(1,-0.5,-0.5))}
