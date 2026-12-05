/* Pure analytic teaching model. No hardware simulation or external services. */
(function (root) {
  "use strict";
  const methods = ["qrda", "frqa", "qrds", "qrma", "frqi", "neqr"];
  function integer(v, lo, hi, name) {
    if (!Number.isInteger(v) || v < lo || v > hi) throw new RangeError(name);
    return v;
  }
  function calculate(method, bits, value, address, shots) {
    if (!methods.includes(method)) throw new RangeError("method");
    integer(bits, 2, 8, "width");
    integer(shots, 1, 100000, "shots");
    const image = method === "frqi" || method === "neqr";
    const stereo = method === "qrma";
    const K = image || stereo ? 16 : 8;
    const addressBits = Math.log2(K);
    integer(address, 0, K - 1, "address");
    const fractional = method === "qrds" ? 2 : 0;
    if (method === "qrds" && bits < 3) throw new RangeError("QRDS width");
    const scale = 2 ** fractional;
    const maxWord = 2 ** bits - 1;
    const signed = !image && method !== "qrda";
    const min = signed ? -(2 ** (bits - 1)) + (method === "qrds" ? 1 : 0) : 0;
    const max = signed ? 2 ** (bits - 1) - 1 : maxWord;
    const grid = value * scale;
    integer(grid, min, max, "sample on grid");
    const word = grid < 0 ? grid + 2 ** bits : grid;
    const colorBits = method === "frqi" ? 1 : bits;
    const qubits = addressBits + colorBits;
    const theta = method === "frqi" ? Math.PI * value / (2 * maxWord) : null;
    const p1 = theta === null ? null : Math.sin(theta) ** 2;
    const addressString = address.toString(2).padStart(addressBits, "0");
    const wordString = word.toString(2).padStart(bits, "0");
    const outcomes = method === "frqi" ?
      [0, 1].map((c) => ({
        bits: addressString + c,
        index: 2 * address + c,
        probability: (c ? p1 : 1 - p1) / K
      })) :
      [{bits: addressString + wordString, index: (2 ** bits) * address + word, probability: 1 / K}];
    const missing = (1 - 1 / K) ** shots;
    return {method, bits, value, address, K, qubits, scale, min: min / scale, max: max / scale,
      wordString, addressString, theta, p1, outcomes, missing,
      expectedCoverage: 1 - missing, expectedAddressShots: shots / K,
      channel: stereo ? address % 2 : null, time: stereo ? Math.floor(address / 2) : null,
      row: image ? Math.floor(address / 4) : null, column: image ? address % 4 : null};
  }
  function coverageProbability(K, shots) {
    integer(K, 1, 64, "addresses");
    integer(shots, 0, 100000, "shots");
    let p = new Float64Array(K + 1);
    p[0] = 1;
    for (let s = 0; s < shots; s++) {
      const next = new Float64Array(K + 1);
      for (let j = 0; j <= K; j++) {
        next[j] = p[j] * j / K + (j ? p[j - 1] * (K - j + 1) / K : 0);
      }
      p = next;
    }
    return Math.min(1, Math.max(0, p[K]));
  }
  function sample(result, shots, seed) {
    integer(shots, 1, 100000, "shots");
    integer(seed, 0, 4294967295, "seed");
    let state = seed >>> 0;
    function random() {
      state = (Math.imul(1664525, state) + 1013904223) >>> 0;
      return state / 4294967296;
    }
    const observed = new Set();
    let hits = 0, ones = 0;
    for (let s = 0; s < shots; s++) {
      const address = Math.floor(random() * result.K);
      observed.add(address);
      if (address === result.address) {
        hits++;
        if (result.p1 !== null && random() < result.p1) ones++;
      }
    }
    const estimate = !hits ? null : result.p1 === null ? result.value :
      Math.round(2 * result.max * Math.asin(Math.sqrt(ones / hits)) / Math.PI);
    return {hits, ones, observed: observed.size, coverage: observed.size / result.K, estimate};
  }
  const api = {calculate, coverageProbability, sample};
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.QuantumLab = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
