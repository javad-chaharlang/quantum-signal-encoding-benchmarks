/* Exact single-qubit phase interference with dephasing. */
(function (root) {
  "use strict";
  function calculate(phi, eta) {
    if (!Number.isFinite(phi) || !Number.isFinite(eta) || phi < 0 ||
        phi > 360 || eta < 0 || eta > 1) throw new RangeError("phase/coherence");
    const p0 = (1 + eta * Math.cos(phi * Math.PI / 180)) / 2;
    return {p0, p1:1-p0, purity:(1+eta*eta)/2, visibility:eta};
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = {calculate}; return;
  }
  function start() {
    const host = document.getElementById("interference-explorer");
    if (!host || host.dataset.ready) return;
    host.dataset.ready = "1";
    const fa = document.documentElement.lang === "fa";
    const t = (en, persian) => fa ? persian : en;
    host.innerHTML = '<div class="qil-controls"><label>φ (°)<input id="ie-phi" type="range" min="0" max="360" value="60"></label>'+
      '<label>'+t("Remaining coherence η","همدوسی باقی‌مانده η")+'<input id="ie-eta" type="range" min="0" max="100" value="100"></label></div>'+
      '<button class="md-button" type="button" id="ie-reset">'+t("Reset","بازنشانی")+'</button>'+
      '<svg viewBox="0 0 360 225" width="100%" role="img" aria-label="'+t("Analytic probability fringe","منحنی احتمال تحلیلی")+'">'+
      '<path d="M36 20V180H344 M36 100H336" stroke="currentColor" opacity=".5" fill="none"/>'+
      '<g fill="currentColor" font-size="11"><text x="9" y="24">1</text><text x="9" y="104">0.5</text><text x="19" y="184">0</text><text x="32" y="196">0</text><text x="176" y="196">180°</text><text x="308" y="196">360°</text><text x="151" y="215">φ</text><text x="41" y="13">P(0)</text></g>'+
      '<path id="ie-curve" fill="none" stroke="#147d82" stroke-width="2.5"/><path id="ie-marker" stroke="currentColor" stroke-dasharray="4 4"/><circle id="ie-dot" r="5" fill="#147d82"/></svg>'+
      '<pre dir="ltr" id="ie-state" aria-live="polite"></pre>';
    const el = id => document.getElementById("ie-"+id);
    function refresh() {
      const phi = Number(el("phi").value), eta = Number(el("eta").value)/100;
      const r = calculate(phi,eta), x = 36+300*phi/360, y = 180-160*r.p0;
      const d = Array.from({length:121},(_,i)=>(i?"L":"M")+(36+300*i/120)+" "+(180-160*calculate(3*i,eta).p0)).join(" ");
      el("curve").setAttribute("d",d);
      el("marker").setAttribute("d","M"+x+" 180V"+y);
      el("dot").setAttribute("cx",x); el("dot").setAttribute("cy",y);
      const f = n => n.toFixed(4);
      el("state").textContent = "φ = "+phi+"°, η = "+f(eta)+"\nP(0) = "+f(r.p0)+", P(1) = "+f(r.p1)+"\n"+t("Purity","Tr(ρ²)")+" = "+f(r.purity)+"\n"+t("Visibility","V")+" = "+f(r.visibility);
    }
    ["phi","eta"].forEach(id=>el(id).addEventListener("input",refresh));
    el("reset").addEventListener("click",()=>{el("phi").value=60;el("eta").value=100;refresh();});
    refresh();
  }
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start);else start();
})(typeof globalThis !== "undefined" ? globalThis : this);
