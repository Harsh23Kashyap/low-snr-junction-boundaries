(function(){const a=document.createElement("link").relList;if(a&&a.supports&&a.supports("modulepreload"))return;for(const s of document.querySelectorAll('link[rel="modulepreload"]'))d(s);new MutationObserver(s=>{for(const n of s)if(n.type==="childList")for(const h of n.addedNodes)h.tagName==="LINK"&&h.rel==="modulepreload"&&d(h)}).observe(document,{childList:!0,subtree:!0});function o(s){const n={};return s.integrity&&(n.integrity=s.integrity),s.referrerPolicy&&(n.referrerPolicy=s.referrerPolicy),s.crossOrigin==="use-credentials"?n.credentials="include":s.crossOrigin==="anonymous"?n.credentials="omit":n.credentials="same-origin",n}function d(s){if(s.ep)return;s.ep=!0;const n=o(s);fetch(s.href,n)}})();async function W(){const t=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!t.ok)throw new Error(`HTTP ${t.status}`);const a=await t.json();if(a.schema!==1||!Array.isArray(a.claims))throw new Error("unexpected data shape");return a}function G(t,a){try{const o=localStorage.getItem(t);if(!o)return a;const d=JSON.parse(o);return typeof d=="object"&&d!==null?{...a,...d}:a}catch{return a}}function Y(t,a){try{localStorage.setItem(t,JSON.stringify(a))}catch{}}function K(t,a,o,d){const s={schema:1,package_version:o.package_version,data_sha256:o.data_sha256,claim_ids:d,exported_at:new Date().toISOString(),...a},n=new Blob([JSON.stringify(s,null,1)],{type:"application/json"}),h=document.createElement("a");h.href=URL.createObjectURL(n),h.download=t,h.click(),URL.revokeObjectURL(h.href)}const B=window.matchMedia("(prefers-reduced-motion: reduce)");class Z{constructor(a,o,d,s){this.steps=a,this.intervalMs=o,this.onStep=d,this.onState=s,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(B.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(a){this.step=Math.max(0,Math.min(a,this.steps-1)),this.onStep(this.step)}stop(a){window.clearInterval(this.timer),this.timer=void 0,this.onState(a)}}const F="foj-bench-prefs",b=document.querySelector("#status"),O=document.querySelector("#error"),l=document.querySelector("#app"),A='<svg class="glyph" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 12 L12 2 M12 12 L21 16 M12 12 L4 18"/></svg>',u=t=>t.toFixed(3),g=t=>(t>0?"+":t<0?"-":"")+Math.abs(t).toFixed(3),w=t=>t.replace(/[&<>"]/g,a=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[a]),p=t=>`${t.category} ${t.id.split("_")[1]}`;function f(t,a){const o=t.claims.find(d=>d.id===a);if(!o)throw new Error(`claim ${a} missing`);return w(o.text)}function z(t,a){return typeof a=="string"&&t.cases.some(o=>o.id===a)?a:null}function X(t){if(!Array.isArray(t.cases)||t.cases.length===0)throw new Error("no cases");const a=new Map(t.cases.map(e=>[e.id,e])),o=[...t.cases].sort((e,i)=>e.diff0-i.diff0||e.position-i.position),d=G(F,{selected:t.cases[0].id,compare:t.cases[20]?.id??t.cases[0].id,filter:"all"}),s={selected:z(t,d.selected)??t.cases[0].id,compare:z(t,d.compare)??t.cases[t.cases.length-1].id,filter:["all","blobs","voronoi"].includes(String(d.filter))?String(d.filter):"all"},n=a.get("blobs_050")??t.cases[0];l.innerHTML=`
  <section class="lead" aria-labelledby="q">
    <div class="lead-text">
      <h1 id="q">Does the field of junctions still find boundaries when the noise is as strong as the signal?</h1>
      <p class="lede">At 0 dB PSNR the noise standard deviation equals the full brightness range of the image. Verbin and Zickler fit a small junction model to every patch and let overlapping patches agree on where boundaries run.</p>
      <dl class="pair-list facts">
        <dt>The paper, Figure 7</dt><dd>A boundary F of about 0.75 at 0 dB, read off the plot by eye, above every other detector it was compared with.</dd>
        <dt>Our result, 0 dB</dt><dd>${f(t,"C1")} ${f(t,"C2")}</dd>
        <dt>Control and ablation</dt><dd>${f(t,"C3")}</dd>
      </dl>
      <p><a class="action" href="#bench">Pick an image and inspect its saved maps</a></p>
    </div>
    <figure class="example sheet" aria-labelledby="ex-cap">
      <div class="frames">
        <div><img src="${n.maps.foj_0.png}" width="${n.maps.foj_0.size[1]}" height="${n.maps.foj_0.size[0]}" alt="Saved field of junctions boundary map for ${p(n)} at 0 dB"><p class="mono">with boundary consistency</p></div>
        <div><img src="${n.maps.no_bc_0.png}" width="${n.maps.no_bc_0.size[1]}" height="${n.maps.no_bc_0.size[0]}" alt="Saved boundary map for ${p(n)} at 0 dB with the boundary consistency weight set to 0"><p class="mono">weight set to 0</p></div>
      </div>
      <figcaption id="ex-cap">One saved example, ${p(n)} at 0 dB: per-image F <span class="mono">${u(n.f0.foj)}</span> with boundary consistency, <span class="mono">${u(n.f0.foj_no_bc)}</span> without it, <span class="mono">${u(n.f0.gradient)}</span> for the tuned gradient. Darker ink is a stronger boundary.</figcaption>
    </figure>
  </section>

  <section class="halves stack-grid" aria-label="The paper and our study">
    <article class="half">
      <h2>The paper: synthetic images at full settings (stride 1, 1000 iterations, sub-pixel ground truth)</h2>
      <p><strong>Aim.</strong> Find edges, corners and junctions in images so noisy that ordinary detectors fail.</p>
      <p><strong>Method in plain terms.</strong> Each small patch is described by a vertex and up to three angles that split it into wedges of constant brightness. The fit runs over every patch at once, and a boundary consistency term asks overlapping patches to agree about where their boundaries fall.</p>
      <p><strong>What it showed.</strong> In Figure 7 the field of junctions keeps a boundary F of about 0.75 at 0 dB, read off the plot by eye.</p>
      <h3>What we reproduced: a development slice of 10 images, stride 3, 100 iterations</h3>
      <p>${f(t,"C7")}</p>
      <p class="note">${f(t,"C10")}</p>
    </article>
    <article class="half">
      <h2>Our study: 40 images at 0 dB, stride 3, 100 iterations, against a tuned gradient</h2>
      <p>The paper compared against general detectors. We added the simplest informed control, a Gaussian gradient with its smoothing and threshold tuned on the development slice, and switched the boundary consistency term off to see whether it carries the result.</p>
      <ul class="claims">
        <li>${f(t,"C1")}</li>
        <li>${f(t,"C4")}</li>
        <li>${f(t,"C5")}</li>
      </ul>
      <h3>Our study at 8 dB, same 40 images</h3>
      <p>${f(t,"C6")}</p>
    </article>
  </section>

  <section id="bench" class="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Frame bench: the 40 evaluation images at 0 dB</h2>
    <p class="note">Each frame is a saved field of junctions map from our run. The per-image F values come from results/primary.json through the validated projection. The noisy inputs and edge maps are not shown, because the dataset carries no license.</p>
    <div class="controls" role="group" aria-label="Category">
      <button type="button" data-filter="all">All 40</button>
      <button type="button" data-filter="blobs">Blobs</button>
      <button type="button" data-filter="voronoi">Voronoi</button>
      <span class="spacer"></span>
      <button type="button" id="prev">Previous</button>
      <button type="button" id="next">Next</button>
      <button type="button" id="play">Play through in chart order</button>
      <span id="playstate" class="mono" aria-live="polite">paused</span>
    </div>
    <div class="scroll-region strip-wrap" tabindex="0" role="region" aria-label="Contact strip of saved maps">
      <ul class="strip" id="strip"></ul>
    </div>
    <div class="bench-grid">
      <div class="sheet evidence" id="evidence" aria-live="polite"></div>
      <div class="side">
        <div class="sheet compare">
          <label for="compare-pick">Compare with</label>
          <select id="compare-pick"></select>
          <div id="compare-out"></div>
        </div>
        <div class="sheet export">
          <p>Export the selected case and its comparison as JSON with the data hash and claim ids. <span class="mono">python3 website/tools/check_export.py file.json</span> checks it against the shipped data.</p>
          <button type="button" id="export">Export case record</button>
        </div>
      </div>
    </div>
    <figure class="chart sheet" aria-labelledby="chart-cap">
      <figcaption id="chart-cap">Per-image F, field of junctions minus tuned gradient, 40 images at 0 dB, sorted. Points right of the zero line are images where the field of junctions scored higher. The marked point is the selected image.</figcaption>
      <div class="scroll-region" tabindex="0" role="region" aria-label="Sorted difference chart"><svg id="chart" role="img" aria-labelledby="chart-cap"></svg></div>
    </figure>
  </section>

  <section class="more" aria-label="Details">
    <details><summary>Methods and limits</summary>
      <ul>
        <li>${f(t,"C10")}</li>
        <li>Blobs and voronoi images only; the squares set has no released edge maps.</li>
        <li>The control is a Gaussian gradient, not the paper's comparison detectors (gPb, HED, Ofir et al.), so this says nothing about the paper's ordering against those detectors.</li>
        <li>One noise draw per image and one torch seed. Per-image F uses each method's development-slice threshold.</li>
      </ul>
    </details>
    <details><summary>Validation and rerun</summary>
      <ul><li>${f(t,"C8")}</li><li>${f(t,"C9")}</li></ul>
    </details>
    <details><summary>Evidence</summary>
      <ul class="mono small" id="evidence-list"></ul>
    </details>
    <details><summary>Sources and licenses</summary>
      <ul>
        <li>Paper: Dor Verbin and Todd Zickler, Field of Junctions: Extracting Boundary Structure at Low SNR, ICCV 2021, <a href="https://arxiv.org/abs/2011.13866">arXiv 2011.13866</a>.</li>
        <li>Code: <a href="https://github.com/dorverbin/fieldofjunctions">dorverbin/fieldofjunctions</a>, run locally; it has no license file, so none of it is copied here.</li>
        <li>Dataset: <a href="http://vision.seas.harvard.edu/foj/">project page</a>; no license stated, so its images are not redistributed. The maps shown are our own run's outputs.</li>
        <li>Design review used the Unslop signs list by Damir Sokolovsky, CC BY 4.0.</li>
      </ul>
    </details>
  </section>`;const h=l.querySelector("#strip"),I=l.querySelector("#evidence"),v=l.querySelector("#compare-pick"),N=l.querySelector("#compare-out"),L=l.querySelector("#chart"),j=l.querySelector("#play"),$=l.querySelector("#playstate");h.innerHTML=t.cases.map(e=>`<li data-cat="${e.category}"><button type="button" class="frame" data-case="${e.id}" aria-pressed="false" aria-label="${p(e)}, difference ${g(e.diff0)}">
    <img src="${e.maps.foj_0.png}" alt="" width="${e.maps.foj_0.size[1]}" height="${e.maps.foj_0.size[0]}" loading="lazy"><span class="mono">${p(e)}</span>${A}</button></li>`).join(""),v.innerHTML=t.cases.map(e=>`<option value="${e.id}">${p(e)}</option>`).join(""),l.querySelector("#evidence-list").innerHTML=t.claims.map(e=>`<li>${w(e.id)}: ${w(e.label??"")}</li>`).join("")+`<li>data sha256 ${w(t.data_sha256)}</li><li>validation passed: ${t.validation.passed?"yes":"no"}</li>`;const R=()=>Y(F,s);function D(){const E=o.map(r=>r.diff0),S=Math.min(-.05,...E),T=Math.max(.05,...E),m=r=>72+(r-S)/(T-S)*552,q=r=>16+r/(o.length-1)*148,V=[S,0,T].map(r=>Math.round(r*100)/100);L.setAttribute("viewBox","0 0 640 200"),L.innerHTML=`
      ${V.map(r=>`<line class="grid" x1="${m(r)}" x2="${m(r)}" y1="16" y2="164"/><text class="tick" x="${m(r)}" y="182" text-anchor="middle">${r===0?"0":g(r).replace(/0$/,"")}</text>`).join("")}
      <line class="zero" x1="${m(0)}" x2="${m(0)}" y1="16" y2="164"/>
      <text class="tick" x="64" y="20" text-anchor="end">lowest</text>
      <text class="tick" x="64" y="164" text-anchor="end">highest</text>
      ${o.map((r,P)=>r.id===s.selected?`<g class="sel" transform="translate(${m(r.diff0)} ${q(P)})"><circle r="7"/><path d="M0 0 L0 -7 M0 0 L6.1 3.5 M0 0 L-6.1 3.5"/></g>`:`<circle class="pt${r.id===s.compare?" cmp":""}" cx="${m(r.diff0)}" cy="${q(P)}" r="3.2"/>`).join("")}`}function U(e){const i=e.position;return`<h3>${p(e)} <span class="glyph-inline">${A}</span></h3>
      <div class="frames">
        <div><img src="${e.maps.foj_0.png}" width="${e.maps.foj_0.size[1]}" height="${e.maps.foj_0.size[0]}" alt="Field of junctions boundary map for ${p(e)} at 0 dB"><p class="mono">0 dB, with boundary consistency</p></div>
        <div><img src="${e.maps.no_bc_0.png}" width="${e.maps.no_bc_0.size[1]}" height="${e.maps.no_bc_0.size[0]}" alt="Boundary map for ${p(e)} at 0 dB with the boundary consistency weight set to 0"><p class="mono">0 dB, weight set to 0</p></div>
        <div><img src="${e.maps.foj_8.png}" width="${e.maps.foj_8.size[1]}" height="${e.maps.foj_8.size[0]}" alt="Field of junctions boundary map for ${p(e)} at 8 dB"><p class="mono">8 dB, with boundary consistency</p></div>
      </div>
      <h4 class="rows-h">Per-image F for ${p(e)}</h4>
      <ul class="frows">
        <li><span class="arm">Field of junctions</span><span class="mono">0 dB ${u(e.f0.foj)}</span><span class="mono">8 dB ${u(e.f8.foj)}</span></li>
        <li><span class="arm">Tuned gradient</span><span class="mono">0 dB ${u(e.f0.gradient)}</span><span class="mono">8 dB ${u(e.f8.gradient)}</span></li>
        <li><span class="arm">Weight set to 0</span><span class="mono">0 dB ${u(e.f0.foj_no_bc)}</span><span class="mono">8 dB not run</span></li>
        <li><span class="arm">Field of junctions minus gradient</span><span class="mono">0 dB ${g(e.diff0)}</span><span class="mono">8 dB ${g(e.diff8)}</span></li>
      </ul>
      <dl class="pair-list mono small">
        <dt>F values</dt><dd>results/primary.json#/by_psnr/0/foj/per_image_f/${i}</dd>
        <dt>Map file</dt><dd>${e.maps.foj_0.npy}</dd>
        <dt>Map sha256</dt><dd class="hash">${e.maps.foj_0.npy_sha256}</dd>
      </dl>`}function J(e,i){if(e.id===i.id)return`<p>Pick a different image to compare with ${p(e)}.</p>`;const c=(M,k)=>g(M-k);return`<h4 class="rows-h" id="compare-cap">${p(e)} against ${p(i)}, 0 dB</h4>
      <ul class="frows">
        <li><span class="arm">Field of junctions</span><span class="mono">${u(e.f0.foj)} against ${u(i.f0.foj)}</span><span class="mono">gap ${c(e.f0.foj,i.f0.foj)}</span></li>
        <li><span class="arm">Tuned gradient</span><span class="mono">${u(e.f0.gradient)} against ${u(i.f0.gradient)}</span><span class="mono">gap ${c(e.f0.gradient,i.f0.gradient)}</span></li>
        <li><span class="arm">Minus gradient</span><span class="mono">${g(e.diff0)} against ${g(i.diff0)}</span><span class="mono">gap ${c(e.diff0,i.diff0)}</span></li>
      </ul>
      <p id="compare-line">${p(e)}: the field of junctions ${e.diff0>0?"beat":e.diff0<0?"trailed":"tied"} the gradient; ${p(i)}: it ${i.diff0>0?"beat":i.diff0<0?"trailed":"tied"} it.</p>`}function y(){const e=a.get(s.selected),i=a.get(s.compare);h.querySelectorAll(".frame").forEach(c=>c.setAttribute("aria-pressed",String(c.dataset.case===s.selected))),h.querySelectorAll("li").forEach(c=>{c.hidden=s.filter!=="all"&&c.dataset.cat!==s.filter}),l.querySelectorAll("[data-filter]").forEach(c=>c.setAttribute("aria-pressed",String(c.dataset.filter===s.filter))),I.innerHTML=U(e),v.value=i.id,N.innerHTML=J(e,i),D(),R()}const x=()=>t.cases.filter(e=>s.filter==="all"||e.category===s.filter).map(e=>e.id),C=e=>{const i=x(),c=i.indexOf(s.selected);s.selected=i[(c<0?0:c+e+i.length)%i.length],y()};h.addEventListener("click",e=>{const i=e.target.closest(".frame");i?.dataset.case&&(s.selected=i.dataset.case,y())}),l.querySelectorAll("[data-filter]").forEach(e=>e.addEventListener("click",()=>{s.filter=e.dataset.filter,x().includes(s.selected)||(s.selected=x()[0]),y()})),l.querySelector("#prev").addEventListener("click",()=>C(-1)),l.querySelector("#next").addEventListener("click",()=>C(1)),v.addEventListener("change",()=>{s.compare=v.value,y()});const _=new Z(o.length,700,e=>{s.selected=o[e].id,y()},e=>{$.textContent=e,j.textContent=e==="playing"?"Pause":"Play through in chart order"});j.hidden=B.matches,B.matches&&($.textContent="step with Previous and Next"),j.addEventListener("click",()=>{if($.textContent==="playing"){_.pause();return}s.filter="all",$.textContent==="done"&&_.reset(),_.play()}),l.querySelector("#export").addEventListener("click",()=>{const e=a.get(s.selected),i=a.get(s.compare);K(`foj-case-${e.id}.json`,{kind:"foj case record",stamp:"three-wedge junction",selected:{id:e.id,f0:e.f0,f8:e.f8,diff0:e.diff0,diff8:e.diff8,map_npy:e.maps.foj_0.npy,map_sha256:e.maps.foj_0.npy_sha256},compared_with:{id:i.id,f0:i.f0,diff0:i.diff0},settings:t.settings},t,["C1","C2","C3","C10"])}),y()}async function H(){b.setAttribute("aria-busy","true"),b.textContent="Loading saved results",O.hidden=!0,l.hidden=!0;try{const t=await W();X(t),l.hidden=!1,l.setAttribute("data-ready",""),b.setAttribute("aria-busy","false"),b.textContent="Saved results loaded"}catch{b.setAttribute("aria-busy","false"),b.textContent="",O.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{H()});H();
