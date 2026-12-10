"""Freeze the G+N fusion parameters for the bundle (REGISTRATION-GN-FUSION.md): the all-development temperatures
from gn-fusion-dev.json and w_G = r_G / (r_G + r_N) from each channel's single public score.
usage: python make_gn_params.py R_G [R_N=0.295]   -> gn-fusion-params.json
"""
import json
import sys
from pathlib import Path

import gn_fusion as GF

HERE = Path(__file__).resolve().parent
r_G = float(sys.argv[1])
r_N = float(sys.argv[2]) if len(sys.argv) > 2 else 0.295
dev = json.loads((HERE / "gn-fusion-dev.json").read_text())
T = dev["frozen_temperatures"]
params = dict(policy=GF.POLICY, T_G=T["T_G"], T_N=T["T_N"], w_G=r_G / (r_G + r_N), r_G=r_G, r_N=r_N,
              rule="w_G = r_G / (r_G + r_N); r_N = B0 public 59522055, r_G = M5 v2 public 59666035",
              registration="docs/research/geometric-ranker-20261208/REGISTRATION-GN-FUSION.md")
(HERE / "gn-fusion-params.json").write_text(json.dumps(params, indent=1) + "\n")
print(json.dumps(params, indent=1))
