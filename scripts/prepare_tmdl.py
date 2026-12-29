"""Create a machine-specific TMDL script for a blank Desktop report, without generating PBIX."""
from pathlib import Path
import argparse
p=argparse.ArgumentParser();p.add_argument('--data-root',required=True);p.add_argument('--out',default='AeroMetrics_Model_Local.tmdl')
a=p.parse_args(); root=Path(a.data_root).resolve()
if not (root/'FactFlights.csv').is_file(): raise SystemExit('Missing curated FactFlights.csv')
src=Path(__file__).resolve().parents[1]/'powerbi/AeroMetrics_Model.tmdl'
text=src.read_text(); text=text.replace('C:\\AeroMetrics\\data\\curated',str(root).replace('"','""'))
Path(a.out).write_text(text)
print('Open a blank Power BI Desktop report, enter TMDL view, paste and Apply:',Path(a.out).resolve())
