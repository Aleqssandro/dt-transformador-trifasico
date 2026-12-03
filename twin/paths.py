from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / 'model'
DATA = ROOT / 'data' / 'measurements.xlsx'
STATE = ROOT / 'visualization' / 'state_simu.pvsm'
RUNTIME = ROOT / 'runtime'
RUNS = RUNTIME / 'runs'
PUBLISHED = RUNTIME / 'published'
