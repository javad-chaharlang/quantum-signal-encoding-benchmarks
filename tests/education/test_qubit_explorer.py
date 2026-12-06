"""Check the analytic browser qubit model and bilingual parity."""

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2] / "learning"


def test_qubit_explorer_parity():
    en = ROOT / "en" / "javascripts" / "qubit-explorer.js"
    fa = ROOT / "fa" / "javascripts" / "qubit-explorer.js"
    assert en.read_bytes() == fa.read_bytes()


def test_qubit_explorer_model():
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is required for browser model validation")
    script = """
const assert = require("node:assert/strict");
const {calculate} = require(process.argv[1]);
const close = (x,y) => assert.ok(Math.abs(x-y)<1e-12);
for(const [t,p,r] of [[0,250,[0,0,1]],[180,0,[0,0,-1]],
    [90,0,[1,0,0]],[90,90,[0,1,0]],[90,180,[-1,0,0]]]){
    const q=calculate(t,p);
    q.r.forEach((v,i)=>close(v,r[i]));
    q.plus.forEach((v,i)=>close(v,(1+r[i])/2));
}
for(let t=0;t<=180;t+=15)for(let p=0;p<=360;p+=30){
    const q=calculate(t,p),[a,b,c]=q.amplitudes;
    close(a*a+b*b+c*c,1);
    close(q.r.reduce((s,v)=>s+v*v,0),1);
    close(q.r[0],2*a*b); close(q.r[1],2*a*c);
    close(q.r[2],a*a-b*b-c*c);
}
assert.throws(()=>calculate(-1,0),RangeError);
assert.throws(()=>calculate(90,NaN),RangeError);
"""
    path = ROOT / "en" / "javascripts" / "qubit-explorer.js"
    subprocess.run([node, "-e", script, str(path)], check=True, timeout=30)
