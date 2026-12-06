/* Analytic single-qubit gate explorer. Complex pairs are [real, imaginary]. */
(function () {
  "use strict";
  function multiply(a,b){return [a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0]];}
  function add(a,b){return [a[0]+b[0],a[1]+b[1]];}
  function calculate(gate,input,angle){
    if(!Number.isFinite(angle)||angle < -360||angle > 360)throw new RangeError("angle");
    const q=Math.SQRT1_2, z=[0,0], one=[1,0], t=angle*Math.PI/180;
    const c=Math.cos(t/2),s=Math.sin(t/2), phase=x=>[Math.cos(x),Math.sin(x)];
    const states={"0":[one,z],"1":[z,one],"+":[[q,0],[q,0]],"-":[[q,0],[-q,0]],"+i":[[q,0],[0,q]]};
    const gates={I:[one,z,z,one],X:[z,one,one,z],Y:[z,[0,-1],[0,1],z],Z:[one,z,z,[-1,0]],
      H:[[q,0],[q,0],[q,0],[-q,0]],S:[one,z,z,[0,1]],T:[one,z,z,phase(Math.PI/4)],
      P:[one,z,z,phase(t)],RX:[[c,0],[0,-s],[0,-s],[c,0]],
      RY:[[c,0],[-s,0],[s,0],[c,0]],RZ:[phase(-t/2),z,z,phase(t/2)]};
    if(!Object.hasOwn(gates,gate)||!Object.hasOwn(states,input))throw new RangeError("gate or input");
    const [a,b]=states[input],m=gates[gate];
    const out=[add(multiply(m[0],a),multiply(m[1],b)),add(multiply(m[2],a),multiply(m[3],b))];
    const [u,v]=out, p=out.map(x=>x[0]*x[0]+x[1]*x[1]);
    return {out,p,r:[2*(u[0]*v[0]+u[1]*v[1]),2*(u[0]*v[1]-u[1]*v[0]),p[0]-p[1]]};
  }
  if(typeof module!=="undefined"&&module.exports){module.exports={calculate};return;}
  function start(){
    const host=document.getElementById("gate-explorer");
    if(!host||host.dataset.ready)return;
    host.dataset.ready="1";
    const fa=document.documentElement.lang==="fa", t=(en,pr)=>fa?pr:en;
    host.innerHTML='<div class="qil-controls"><label>'+t("Gate","گیت")+'<select id="ge-gate">'+
      ["I","X","Y","Z","H","S","T","P","RX","RY","RZ"].map(x=>'<option>'+x+'</option>').join("")+
      '</select></label><label>'+t("Input state","حالت ورودی")+'<select id="ge-input">'+
      ["0","1","+","-","+i"].map(x=>'<option value="'+x+'">|'+x+'⟩</option>').join("")+
      '</select></label><label>θ (°)<input id="ge-angle" type="range" min="-360" max="360" value="60"></label></div>'+
      '<svg viewBox="0 0 320 115" width="100%" role="img" aria-label="'+t("Single-qubit circuit","مدار تک‌کیوبیتی")+'">'+
      '<path d="M54 38H280" stroke="currentColor" stroke-width="2"/><text id="ge-label" x="10" y="42" fill="currentColor" font-size="14">|0⟩</text>'+
      '<rect x="132" y="19" width="60" height="38" rx="5" fill="#147d82"/><text id="ge-symbol" x="162" y="43" fill="white" text-anchor="middle" font-size="15">H</text>'+
      '<g fill="currentColor" font-size="11"><text x="8" y="80">P(0)</text><text x="8" y="102">P(1)</text></g>'+
      '<rect x="48" y="69" width="240" height="13" rx="3" fill="currentColor" opacity=".10"/><rect x="48" y="91" width="240" height="13" rx="3" fill="currentColor" opacity=".10"/>'+
      '<rect id="ge-p0" x="48" y="69" height="13" rx="3" fill="#147d82"/><rect id="ge-p1" x="48" y="91" height="13" rx="3" fill="#3985d3"/></svg>'+
      '<pre dir="ltr" id="ge-state" aria-live="polite"></pre>';
    const el=id=>document.getElementById("ge-"+id);
    function refresh(){
      const g=el("gate").value,i=el("input").value,a=Number(el("angle").value);
      const q=calculate(g,i,a),f=x=>(Math.abs(x)<1e-12?0:x).toFixed(4);
      el("angle").disabled=!["P","RX","RY","RZ"].includes(g);
      el("label").textContent="|"+i+"⟩";el("symbol").textContent=g;
      el("p0").setAttribute("width",240*q.p[0]);el("p1").setAttribute("width",240*q.p[1]);
      el("state").textContent="θ = "+a+"°\n|ψ⟩ = ("+q.out[0].map(f).join(", ")+")|0⟩ + ("+q.out[1].map(f).join(", ")+")|1⟩\nP(0) = "+f(q.p[0])+", P(1) = "+f(q.p[1])+"\nr = ("+q.r.map(f).join(", ")+")";
    }
    ["gate","input","angle"].forEach(id=>el(id).addEventListener("input",refresh));
    el("gate").value="H";refresh();
  }
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start);else start();
})();
