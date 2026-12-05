/* Local browser UI, shared by English and Persian pages. */
(function () {
  "use strict";
  const fa = document.documentElement.lang === "fa";
  const t = (en, persian) => fa ? persian : en;
  function start() {
    const host = document.getElementById("quantum-interactive");
    if (!host || host.dataset.ready) return;
    host.dataset.ready = "1";
    const api = window.QuantumLab;
    if (!api) { host.textContent = t("Model failed to load.", "بارگذاری مدل ناموفق بود."); return; }
    host.innerHTML = `
      <div class="qil-controls">
        <label>${t("Representation", "روش نمایش")}<select id="qil-method">
          <option value="qrda">QRDA</option><option value="frqa">FRQA</option>
          <option value="qrds">QRDS</option><option value="qrma">QRMA-inspired</option>
          <option value="frqi" selected>FRQI</option><option value="neqr">NEQR</option>
        </select></label>
        <label>${t("Value width / precision", "عرض یا دقت مقدار")}<select id="qil-bits">
          ${[2,3,4,5,6,7,8].map(n => '<option '+(n===4?'selected':'')+'>'+n+'</option>').join("")}
        </select></label>
        <label>${t("Selected address", "آدرس انتخابی")}<input id="qil-address" type="number" min="0" max="15" value="5"></label>
        <label>${t("Sample / intensity", "نمونه / شدت")}<input id="qil-value" type="number" value="5"></label>
        <label>${t("Total shots", "تعداد اندازه‌گیری")}<select id="qil-shots">
          ${[8,16,32,64,128,512,2048,8192].map(n=>'<option '+(n===128?'selected':'')+'>'+n+'</option>').join("")}
        </select></label>
        <label>${t("Sampling seed", "بذر نمونه‌گیری")}<input id="qil-seed" type="number" min="0" max="4294967295" value="42"></label>
      </div>
      <p class="qil-note">${t("QRDA uses unsigned input directly; QRDS reserves two fractional bits and excludes the most-negative code. Audio box: 8 addresses; image: 4×4; stereo: 2×8.", "QRDA ورودی بدون علامت دارد؛ QRDS دو بیت کسری دارد و منفی‌ترین کلمه حذف می‌شود. صوت: ۸ آدرس؛ تصویر: ۴×۴؛ استریو: ۲×۸.")}</p>
      <div id="qil-output" aria-live="polite"></div>
      <button type="button" class="md-button md-button--primary" id="qil-run">${t("Run seeded sampling", "اجرای نمونه‌گیری با بذر مشخص")}</button>
      <div id="qil-sampled" aria-live="polite"></div>`;
    const el = (id) => document.getElementById("qil-" + id);
    let result;
    function refresh() {
      try {
        const method = el("method").value;
        const bits = Math.max(method === "qrds" ? 3 : 2, Number(el("bits").value));
        el("bits").value = bits;
        el("bits").options[0].disabled = method === "qrds";
        const K = ["frqi","neqr","qrma"].includes(method) ? 16 : 8;
        const scale = method === "qrds" ? 4 : 1;
        const signed = ["frqa","qrds","qrma"].includes(method);
        const lo = signed ? (-(2 ** (bits - 1)) + (method === "qrds" ? 1 : 0)) / scale : 0;
        const hi = (signed ? 2 ** (bits - 1) - 1 : 2 ** bits - 1) / scale;
        el("value").min = lo; el("value").max = hi; el("value").step = 1/scale;
        el("address").max = K - 1;
        const v = Math.max(lo, Math.min(hi, Math.round((Number(el("value").value)||0)*scale)/scale));
        const address = Math.max(0, Math.min(K-1, Math.round(Number(el("address").value)||0)));
        el("value").value = v; el("address").value = address;
        const shots = Number(el("shots").value);
        result = api.calculate(method,bits,v,address,shots);
        const r = result;
        const cov = api.coverageProbability(r.K,shots);
        const angle = r.theta === null ? "" : `<div class="qil-angle"><div class="qil-pixel" style="background:rgb(${Math.round(255*v/hi)},${Math.round(255*v/hi)},${Math.round(255*v/hi)})"></div><svg viewBox="0 0 180 140" role="img" aria-label="Conditional color qubit"><circle cx="90" cy="70" r="52" fill="none" stroke="currentColor"/><ellipse cx="90" cy="70" rx="52" ry="15" fill="none" stroke="currentColor" stroke-dasharray="4 4"/><path d="M90 10V130" stroke="currentColor" opacity=".5"/><path d="M90 70L${90+52*Math.sin(2*r.theta)} ${70-52*Math.cos(2*r.theta)}" stroke="#159f95" stroke-width="3"/><text x="95" y="12" font-size="10" fill="currentColor">|0⟩</text><text x="95" y="137" font-size="10" fill="currentColor">|1⟩</text></svg><div dir="ltr">θ = ${(r.theta*180/Math.PI).toFixed(2)}°<br>RY = ${(r.theta*360/Math.PI).toFixed(2)}°<br>P(1|a) = ${r.p1.toFixed(5)}</div></div>`;
        const addr = r.channel === null ? r.row === null ? "" : ` (row=${r.row}, col=${r.column})` : ` (channel=${r.channel}, time=${r.time})`;
        const cards = [[t("Data qubits","کیوبیت داده"),r.qubits],[t("Address box","جعبه آدرس"),r.K],[t("Expected coverage","پوشش مورد انتظار"),(100*r.expectedCoverage).toFixed(2)+"%"],[t("Full coverage probability","احتمال پوشش کامل"),(100*cov).toFixed(2)+"%"]];
        el("output").innerHTML = '<div class="qil-metrics">'+cards.map(([k,v])=>'<div><small>'+k+'</small><strong>'+v+'</strong></div>').join("")+'</div>'
          + '<p dir="ltr">address = '+r.addressString+addr+(r.theta===null?' · word = '+r.wordString:'')+'</p>'+angle
          + '<table><thead><tr><th>'+t("Basis string","رشته پایه")+'</th><th>'+t("Index","اندیس")+'</th><th>'+t("Joint probability","احتمال مشترک")+'</th></tr></thead><tbody>'
          +r.outcomes.map(o=>'<tr><td><code>'+o.bits+'</code></td><td>'+o.index+'</td><td>'+o.probability.toFixed(6)+'</td></tr>').join("")+'</tbody></table>';
        el("sampled").textContent = "";
      } catch (e) { result = null; el("output").textContent = t("Invalid input: ","ورودی نامعتبر: ")+e.message; }
    }
    host.querySelectorAll("input,select").forEach(node=>node.addEventListener("change",refresh));
    el("run").addEventListener("click",()=>{
      if (!result) return;
      try {
        const s = api.sample(result,Number(el("shots").value),Number(el("seed").value));
        el("sampled").textContent = t("Sampled coverage: ","پوشش نمونه‌گیری: ")+(s.coverage*100).toFixed(2)+"% · "+t("Selected address hits: ","مشاهده آدرس انتخابی: ")+s.hits+" · "+t("Estimate: ","تخمین: ")+(s.estimate===null?t("missing","مشاهده نشده"):s.estimate)+(result.p1===null?"":" · "+t("Color-one hits: ","مشاهده رنگ یک: ")+s.ones);
      } catch(e) { el("sampled").textContent = t("Invalid seed.","بذر نامعتبر است."); }
    });
    refresh();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded",start);
  else start();
})();
