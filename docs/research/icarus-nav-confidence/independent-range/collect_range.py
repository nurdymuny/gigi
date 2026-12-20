"""Use the tested original local SITL collector, with one new fault direction."""
import argparse
import math
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from collect import collect

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('case',choices=['nominal','gps_bias','gps_bias_east']);a=p.parse_args()
    fault=('SIM_GPS_GLITCH_Y',math.degrees(-12/(6371000*math.cos(math.radians(-35.363261))))) if a.case=='gps_bias_east' else None
    collect(a.root.resolve(),a.case,fault_override=fault)
