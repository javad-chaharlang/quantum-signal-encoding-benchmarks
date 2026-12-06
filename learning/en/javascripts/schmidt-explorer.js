/* Analytic two-term bipartite pure-state model. */
(function (root) {
  "use strict";
  function calculate(theta, phi) {
    if (!Number.isFinite(theta) || !Number.isFinite(phi) || theta < 0 ||
        theta > 90 || phi < 0 || phi > 360) throw new RangeError("angles");
    const t = theta * Math.PI / 180, p = phi * Math.PI / 180;
    const a = Math.cos(t), b = Math.sin(t);
    const p0 = a*a, p1 = b*b;
    const h = x => x > 0 ? -x * Math.log2(x) : 0;
    return {p0,p1,entropy:h(p0)+h(p1),purity:p0*p0+p1*p1,
      xx:2*a*b*Math.cos(p),xy:2*a*b*Math.sin(p),zz:1};
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = {calculate}; return;
  }
  function start() {
    const host = document.getElementById("schmidt-explorer");
    if (!host || host.dataset.ready) return;
    host.dataset.ready = "1";
    const fa = document.documentElement.lang === "fa";
    const t = (en, persian) => fa ? persian : en;
    host.innerHTML = '<div class="qil-controls"><label>θ (°)<input id="se-theta" type="range" min="0" max="90" value="45"></label>'+
      '<label>φ (°)<input id="se-phi" type="range" min="0" max="360" value="0"></label></div>'+
      '<button class="md-button" type="button" id="se-reset">'+t("Reset","بازنشانی")+'</button>'+
      '<svg viewBox="0 0 340 190" width="100%" role="img" aria-label="'+t("Joint computational basis probabilities","احتمال‌های مشترک پایه محاسباتی")+'">'+
      '<path d="M35 20V150H325 M35 85H325" stroke="currentColor" opacity=".5" fill="none"/>'+
      '<g fill="currentColor" font-size="11"><text x="15" y="24">1</text><text x="8" y="89">0.5</text><text x="15" y="154">0</text>'+
      '<text x="62" y="168">00</text><text x="133" y="168">01</text><text x="205" y="168">10</text><text x="278" y="168">11</text></g>'+
      '<rect id="se-bar0" x="48" y="20" width="48" height="130" fill="#147d82"/><rect id="se-bar1" x="264" y="150" width="48" height="0" fill="#147d82"/></svg>'+
      '<pre dir="ltr" id="se-state" aria-live="polite"></pre>';
    const el = id => document.getElementById("se-"+id);
    function refresh() {
      const theta = Number(el("theta").value), phi = Number(el("phi").value);
      const q = calculate(theta,phi);
      [q.p0,q.p1].forEach((p,i)=>{
        el("bar"+i).setAttribute("height",130*p);
        el("bar"+i).setAttribute("y",150-130*p);
      });
      const f = n => (Math.abs(n)<1e-12?0:n).toFixed(4);
      el("state").textContent = "θ="+theta+"°, φ="+phi+"°\nP(00) = "+f(q.p0)+", P(11) = "+f(q.p1)+
        "\nS = "+f(q.entropy)+" bits, Tr(ρ_A²) = "+f(q.purity)+
        "\n⟨XX⟩ = "+f(q.xx)+", ⟨XY⟩ = "+f(q.xy)+", ⟨ZZ⟩ = "+f(q.zz);
    }
    ["theta","phi"].forEach(id=>el(id).addEventListener("input",refresh));
    el("reset").addEventListener("click",()=>{el("theta").value=45;el("phi").value=0;refresh();});
    refresh();
  }
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start);else start();
})(typeof globalThis !== "undefined" ? globalThis : this);
