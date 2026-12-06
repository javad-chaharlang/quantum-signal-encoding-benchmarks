"""Validate the pure-state Schmidt browser model and bilingual parity."""

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2] / "learning"


def test_schmidt_explorer_parity():
    en = ROOT / "en" / "javascripts" / "schmidt-explorer.js"
    fa = ROOT / "fa" / "javascripts" / "schmidt-explorer.js"
    assert en.read_bytes() == fa.read_bytes()


def test_schmidt_explorer_model():
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is required for browser model validation")
    script = """
const assert = require("node:assert/strict");
const {calculate} = require(process.argv[1]);
const close = (x,y) => assert.ok(Math.abs(x-y)<1e-12);
for(const [theta,phi,p0,p1,s,xx,xy] of [
    [0,0,1,0,0,0,0],[90,0,0,1,0,0,0],
    [45,0,.5,.5,1,1,0],[45,90,.5,.5,1,0,1],[45,180,.5,.5,1,-1,0],
    [30,0,.75,.25,.8112781244591328,Math.sqrt(3)/2,0]]){
    const q=calculate(theta,phi);
    close(q.p0,p0); close(q.p1,p1); close(q.entropy,s);
    close(q.xx,xx); close(q.xy,xy); close(q.zz,1);
    close(q.purity,p0*p0+p1*p1);
}
for(let theta=0;theta<=90;theta+=5)for(let phi=0;phi<=360;phi+=15){
    const q=calculate(theta,phi);
    close(q.p0+q.p1,1);
    close(q.xx*q.xx+q.xy*q.xy,4*q.p0*q.p1);
    close(q.entropy,calculate(theta,0).entropy);
    assert.ok(q.entropy>=-1e-12 && q.entropy<=1+1e-12);
}
assert.throws(()=>calculate(91,1),RangeError);
assert.throws(()=>calculate(90,-1),RangeError);
assert.throws(()=>calculate(NaN,1),RangeError);
"""
    path = ROOT / "en" / "javascripts" / "schmidt-explorer.js"
    subprocess.run([node, "-e", script, str(path)], check=True, timeout=30)
