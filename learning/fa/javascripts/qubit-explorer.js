/* Ideal single-qubit model; no hardware or network access. */
(function (root) {
  "use strict";
  function calculate(theta, phi) {
    if (!Number.isFinite(theta) || !Number.isFinite(phi) || theta < 0 ||
        theta > 180 || phi < 0 || phi > 360) throw new RangeError("angles");
    const t = theta * Math.PI / 180, p = phi * Math.PI / 180;
    const r = [Math.sin(t)*Math.cos(p), Math.sin(t)*Math.sin(p), Math.cos(t)];
    return {r, plus:r.map(x => (1+x)/2),
      amplitudes:[Math.cos(t/2), Math.sin(t/2)*Math.cos(p), Math.sin(t/2)*Math.sin(p)]};
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = {calculate}; return;
  }
  function start() {
    const host = document.getElementById("qubit-explorer");
    if (!host || host.dataset.ready) return;
    host.dataset.ready = "1";
    const fa = document.documentElement.lang === "fa";
    const t = (en, persian) => fa ? persian : en;
    host.innerHTML = '<div class="qil-controls"><label>θ (°)<input id="qe-theta" type="range" min="0" max="180" value="60"></label>'+
      '<label>φ (°)<input id="qe-phi" type="range" min="0" max="360" value="45"></label></div>'+
      '<button class="md-button" type="button" id="qe-reset">'+t("Reset","بازنشانی")+'</button>'+
      '<div dir="ltr"><svg viewBox="0 0 320 300" width="100%" role="img" aria-label="'+t("Bloch vector projection","تصویر بردار بلاخ")+'">'+
      '<circle cx="160" cy="145" r="105" fill="#147d82" fill-opacity=".08" stroke="currentColor"/>'+
      '<ellipse cx="160" cy="145" rx="105" ry="38" fill="none" stroke="currentColor" stroke-dasharray="4 4"/>'+
      '<path d="M160 28V262 M45 145H275 M160 181V109" stroke="currentColor" opacity=".55"/>'+
      '<g fill="currentColor" font-size="12"><text x="169" y="24">|0⟩</text><text x="169" y="278">|1⟩</text><text x="280" y="145">x</text><text x="170" y="104">y</text></g>'+
      '<line id="qe-vector" x1="160" y1="145" x2="160" y2="40" stroke="#147d82" stroke-width="4"/><circle id="qe-tip" cx="160" cy="40" r="5" fill="#147d82"/></svg></div>'+
      '<pre dir="ltr" id="qe-state"></pre><div id="qe-prob" aria-live="polite"></div>';
    const el = id => document.getElementById("qe-"+id);
    function refresh() {
      const theta = Number(el("theta").value), phi = Number(el("phi").value);
      const q = calculate(theta,phi), [x,y,z] = q.r, [a,b,c] = q.amplitudes;
      // Orthographic projection: screen axes x and sin(elevation)*y - cos(elevation)*z.
      const sx = 160+105*x, sy = 145-105*(Math.cos(Math.PI/9)*z+Math.sin(Math.PI/9)*y);
      el("vector").setAttribute("x2",sx); el("vector").setAttribute("y2",sy);
      el("tip").setAttribute("cx",sx); el("tip").setAttribute("cy",sy);
      const f = n => (Math.abs(n)<1e-12?0:n).toFixed(4);
      el("state").textContent = "θ="+theta+"°, φ="+phi+"°\n|ψ⟩ = "+f(a)+"|0⟩ + ("+f(b)+(c<0?" - ":" + ")+f(Math.abs(c))+"i)|1⟩\nr = ("+q.r.map(f).join(", ")+")";
      el("prob").innerHTML = "<table><thead><tr><th>"+t("Basis","پایه")+"</th><th>P(+1)</th><th>P(−1)</th></tr></thead><tbody>"+
        q.plus.map((p,i)=>"<tr><td>"+"XYZ"[i]+"</td><td>"+f(p)+"</td><td>"+f(1-p)+"</td></tr>").join("")+"</tbody></table>";
    }
    ["theta","phi"].forEach(id=>el(id).addEventListener("input",refresh));
    el("reset").addEventListener("click",()=>{el("theta").value=60;el("phi").value=45;refresh();});
    refresh();
  }
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start);else start();
})(typeof globalThis !== "undefined" ? globalThis : this);
