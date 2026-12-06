"""Test the browser interference model and bilingual code parity."""

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2] / "learning"


def test_interference_explorer_parity():
    en = ROOT / "en" / "javascripts" / "interference-explorer.js"
    fa = ROOT / "fa" / "javascripts" / "interference-explorer.js"
    assert en.read_bytes() == fa.read_bytes()


def test_interference_explorer_model():
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is required for browser model validation")
    script = """
const assert = require("node:assert/strict");
const {calculate} = require(process.argv[1]);
const close = (x,y) => assert.ok(Math.abs(x-y)<1e-12);
for(const [phi,eta,p] of [[0,1,1],[180,1,0],[90,1,.5],[60,1,.75],
    [180,.4,.3],[0,.4,.7],[30,0,.5],[360,1,1]]){
    const q=calculate(phi,eta);
    close(q.p0,p); close(q.p1,1-p);
    close(q.purity,(1+eta*eta)/2);
    close(q.visibility,eta);
}
for(let eta=0;eta<=1;eta+=.1)for(let phi=0;phi<=360;phi+=15){
    const q=calculate(phi,eta);
    assert.ok(q.p0>=0 && q.p0<=1);
    close(q.p0+q.p1,1);
    close(q.p0,.5+eta*(calculate(phi,1).p0-.5));
}
assert.throws(()=>calculate(361,1),RangeError);
assert.throws(()=>calculate(90,-.1),RangeError);
assert.throws(()=>calculate(NaN,1),RangeError);
"""
    path = ROOT / "en" / "javascripts" / "interference-explorer.js"
    subprocess.run([node, "-e", script, str(path)], check=True, timeout=30)
