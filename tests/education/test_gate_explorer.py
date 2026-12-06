"""Validate the single-qubit gate explorer against independent identities."""

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2] / "learning"


def test_gate_explorer_parity():
    en = ROOT / "en" / "javascripts" / "gate-explorer.js"
    fa = ROOT / "fa" / "javascripts" / "gate-explorer.js"
    assert en.read_bytes() == fa.read_bytes()


def test_gate_explorer_model():
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is required for browser model validation")
    script = """
const assert=require("node:assert/strict");
const {calculate}=require(process.argv[1]);
const close=(a,b)=>assert.ok(Math.abs(a-b)<1e-12);
const vector=(a,b)=>a.forEach((v,i)=>close(v,b[i]));
vector(calculate("H","0",0).r,[1,0,0]);
vector(calculate("Z","+",0).r,[-1,0,0]);
vector(calculate("S","+",0).r,[0,1,0]);
vector(calculate("Y","0",0).out[1],[0,1]);
vector(calculate("RX","0",90).r,[0,-1,0]);
vector(calculate("RY","0",60).p,[.75,.25]);
vector(calculate("RZ","+",90).r,[0,1,0]);
vector(calculate("T","+",0).r,[Math.SQRT1_2,Math.SQRT1_2,0]);
for(const g of ["I","X","Y","Z","H","S","T","P","RX","RY","RZ"])
for(const i of ["0","1","+","-","+i"])
for(let a=-360;a<=360;a+=30){
    const q=calculate(g,i,a);
    close(q.p[0]+q.p[1],1);
    close(q.r.reduce((s,v)=>s+v*v,0),1);
}
assert.throws(()=>calculate("bad","0",0),RangeError);
assert.throws(()=>calculate("H","0",NaN),RangeError);
"""
    path = ROOT / "en" / "javascripts" / "gate-explorer.js"
    subprocess.run([node, "-e", script, str(path)], check=True, timeout=30)
