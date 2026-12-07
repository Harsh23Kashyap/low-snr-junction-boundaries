import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface MapRef { png: string; npy: string; npy_sha256: string; size: [number, number] }
interface Case {
  id: string; category: string; position: number;
  f0: { foj: number; gradient: number; foj_no_bc: number };
  f8: { foj: number; gradient: number };
  diff0: number; diff0_no_bc: number; diff8: number;
  maps: { foj_0: MapRef; no_bc_0: MapRef; foj_8: MapRef };
}
type Data = StudyData & { cases: Case[]; settings: Record<string, number>; validation: { passed: boolean } };

const PREFS_KEY = "foj-bench-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const GLYPH = '<svg class="glyph" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 12 L12 2 M12 12 L21 16 M12 12 L4 18"/></svg>';
const f3 = (x: number): string => x.toFixed(3);
const signed = (x: number): string => (x > 0 ? "+" : x < 0 ? "-" : "") + Math.abs(x).toFixed(3);
const esc = (s: string): string => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const label = (c: Case): string => `${c.category} ${c.id.split("_")[1]}`;

function claim(data: Data, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return esc(c.text);
}

function validCase(data: Data, id: unknown): string | null {
  return typeof id === "string" && data.cases.some((c) => c.id === id) ? id : null;
}

function render(data: Data): void {
  if (!Array.isArray(data.cases) || data.cases.length === 0) throw new Error("no cases");
  const byId = new Map(data.cases.map((c) => [c.id, c]));
  const order = [...data.cases].sort((a, b) => a.diff0 - b.diff0 || a.position - b.position);
  const saved = readPrefs(PREFS_KEY, { selected: data.cases[0].id, compare: data.cases[20]?.id ?? data.cases[0].id, filter: "all" });
  const state = {
    selected: validCase(data, saved.selected) ?? data.cases[0].id,
    compare: validCase(data, saved.compare) ?? data.cases[data.cases.length - 1].id,
    filter: ["all", "blobs", "voronoi"].includes(String(saved.filter)) ? String(saved.filter) : "all",
  };
  const example = byId.get("blobs_050") ?? data.cases[0];

  app.innerHTML = `
  <section class="lead" aria-labelledby="q">
    <div class="lead-text">
      <h1 id="q">Does the field of junctions still find boundaries when the noise is as strong as the signal?</h1>
      <p class="lede">At 0 dB PSNR the noise standard deviation equals the full brightness range of the image. Verbin and Zickler fit a small junction model to every patch and let overlapping patches agree on where boundaries run.</p>
      <dl class="pair-list facts">
        <dt>The paper, Figure 7</dt><dd>A boundary F of about 0.75 at 0 dB, read off the plot by eye, above every other detector it was compared with.</dd>
        <dt>Our result, 0 dB</dt><dd>${claim(data, "C1")} ${claim(data, "C2")}</dd>
        <dt>Control and ablation</dt><dd>${claim(data, "C3")}</dd>
      </dl>
      <p><a class="action" href="#bench">Pick an image and inspect its saved maps</a></p>
    </div>
    <figure class="example sheet" aria-labelledby="ex-cap">
      <div class="frames">
        <div><img src="${example.maps.foj_0.png}" width="${example.maps.foj_0.size[1]}" height="${example.maps.foj_0.size[0]}" alt="Saved field of junctions boundary map for ${label(example)} at 0 dB"><p class="mono">with boundary consistency</p></div>
        <div><img src="${example.maps.no_bc_0.png}" width="${example.maps.no_bc_0.size[1]}" height="${example.maps.no_bc_0.size[0]}" alt="Saved boundary map for ${label(example)} at 0 dB with the boundary consistency weight set to 0"><p class="mono">weight set to 0</p></div>
      </div>
      <figcaption id="ex-cap">One saved example, ${label(example)} at 0 dB: per-image F <span class="mono">${f3(example.f0.foj)}</span> with boundary consistency, <span class="mono">${f3(example.f0.foj_no_bc)}</span> without it, <span class="mono">${f3(example.f0.gradient)}</span> for the tuned gradient. Darker ink is a stronger boundary.</figcaption>
    </figure>
  </section>

  <section class="halves stack-grid" aria-label="The paper and our study">
    <article class="half">
      <h2>The paper: synthetic images at full settings (stride 1, 1000 iterations, sub-pixel ground truth)</h2>
      <p><strong>Aim.</strong> Find edges, corners and junctions in images so noisy that ordinary detectors fail.</p>
      <p><strong>Method in plain terms.</strong> Each small patch is described by a vertex and up to three angles that split it into wedges of constant brightness. The fit runs over every patch at once, and a boundary consistency term asks overlapping patches to agree about where their boundaries fall.</p>
      <p><strong>What it showed.</strong> In Figure 7 the field of junctions keeps a boundary F of about 0.75 at 0 dB, read off the plot by eye.</p>
      <h3>What we reproduced: a development slice of 10 images, stride 3, 100 iterations</h3>
      <p>${claim(data, "C7")}</p>
      <p class="note">${claim(data, "C10")}</p>
    </article>
    <article class="half">
      <h2>Our study: 40 images at 0 dB, stride 3, 100 iterations, against a tuned gradient</h2>
      <p>The paper compared against general detectors. We added the simplest informed control, a Gaussian gradient with its smoothing and threshold tuned on the development slice, and switched the boundary consistency term off to see whether it carries the result.</p>
      <ul class="claims">
        <li>${claim(data, "C1")}</li>
        <li>${claim(data, "C4")}</li>
        <li>${claim(data, "C5")}</li>
      </ul>
      <h3>Our study at 8 dB, same 40 images</h3>
      <p>${claim(data, "C6")}</p>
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
        <li>${claim(data, "C10")}</li>
        <li>Blobs and voronoi images only; the squares set has no released edge maps.</li>
        <li>The control is a Gaussian gradient, not the paper's comparison detectors (gPb, HED, Ofir et al.), so this says nothing about the paper's ordering against those detectors.</li>
        <li>One noise draw per image and one torch seed. Per-image F uses each method's development-slice threshold.</li>
      </ul>
    </details>
    <details><summary>Validation and rerun</summary>
      <ul><li>${claim(data, "C8")}</li><li>${claim(data, "C9")}</li></ul>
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
  </section>`;

  const strip = app.querySelector<HTMLUListElement>("#strip")!;
  const evidence = app.querySelector<HTMLElement>("#evidence")!;
  const pick = app.querySelector<HTMLSelectElement>("#compare-pick")!;
  const compareOut = app.querySelector<HTMLElement>("#compare-out")!;
  const chart = app.querySelector<SVGSVGElement>("#chart")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;

  strip.innerHTML = data.cases.map((c) => `<li data-cat="${c.category}"><button type="button" class="frame" data-case="${c.id}" aria-pressed="false" aria-label="${label(c)}, difference ${signed(c.diff0)}">
    <img src="${c.maps.foj_0.png}" alt="" width="${c.maps.foj_0.size[1]}" height="${c.maps.foj_0.size[0]}" loading="lazy"><span class="mono">${label(c)}</span>${GLYPH}</button></li>`).join("");
  pick.innerHTML = data.cases.map((c) => `<option value="${c.id}">${label(c)}</option>`).join("");
  app.querySelector("#evidence-list")!.innerHTML = data.claims.map((c) => `<li>${esc(c.id)}: ${esc((c as { label?: string }).label ?? "")}</li>`).join("")
    + `<li>data sha256 ${esc(data.data_sha256)}</li><li>validation passed: ${data.validation.passed ? "yes" : "no"}</li>`;

  const save = (): void => writePrefs(PREFS_KEY, state);

  function drawChart(): void {
    const w = 640, h = 200, padL = 72, padR = 16, padT = 16, padB = 36;
    const vals = order.map((c) => c.diff0);
    const lo = Math.min(-0.05, ...vals), hi = Math.max(0.05, ...vals);
    const x = (v: number): number => padL + ((v - lo) / (hi - lo)) * (w - padL - padR);
    const y = (i: number): number => padT + (i / (order.length - 1)) * (h - padT - padB);
    const ticks = [lo, 0, hi].map((t) => Math.round(t * 100) / 100);
    chart.setAttribute("viewBox", `0 0 ${w} ${h}`);
    chart.innerHTML = `
      ${ticks.map((t) => `<line class="grid" x1="${x(t)}" x2="${x(t)}" y1="${padT}" y2="${h - padB}"/><text class="tick" x="${x(t)}" y="${h - padB + 18}" text-anchor="middle">${t === 0 ? "0" : signed(t).replace(/0$/, "")}</text>`).join("")}
      <line class="zero" x1="${x(0)}" x2="${x(0)}" y1="${padT}" y2="${h - padB}"/>
      <text class="tick" x="${padL - 8}" y="${padT + 4}" text-anchor="end">lowest</text>
      <text class="tick" x="${padL - 8}" y="${h - padB}" text-anchor="end">highest</text>
      ${order.map((c, i) => c.id === state.selected
        ? `<g class="sel" transform="translate(${x(c.diff0)} ${y(i)})"><circle r="7"/><path d="M0 0 L0 -7 M0 0 L6.1 3.5 M0 0 L-6.1 3.5"/></g>`
        : `<circle class="pt${c.id === state.compare ? " cmp" : ""}" cx="${x(c.diff0)}" cy="${y(i)}" r="3.2"/>`).join("")}`;
  }

  function evidenceHtml(c: Case): string {
    const k = c.position;
    return `<h3>${label(c)} <span class="glyph-inline">${GLYPH}</span></h3>
      <div class="frames">
        <div><img src="${c.maps.foj_0.png}" width="${c.maps.foj_0.size[1]}" height="${c.maps.foj_0.size[0]}" alt="Field of junctions boundary map for ${label(c)} at 0 dB"><p class="mono">0 dB, with boundary consistency</p></div>
        <div><img src="${c.maps.no_bc_0.png}" width="${c.maps.no_bc_0.size[1]}" height="${c.maps.no_bc_0.size[0]}" alt="Boundary map for ${label(c)} at 0 dB with the boundary consistency weight set to 0"><p class="mono">0 dB, weight set to 0</p></div>
        <div><img src="${c.maps.foj_8.png}" width="${c.maps.foj_8.size[1]}" height="${c.maps.foj_8.size[0]}" alt="Field of junctions boundary map for ${label(c)} at 8 dB"><p class="mono">8 dB, with boundary consistency</p></div>
      </div>
      <h4 class="rows-h">Per-image F for ${label(c)}</h4>
      <ul class="frows">
        <li><span class="arm">Field of junctions</span><span class="mono">0 dB ${f3(c.f0.foj)}</span><span class="mono">8 dB ${f3(c.f8.foj)}</span></li>
        <li><span class="arm">Tuned gradient</span><span class="mono">0 dB ${f3(c.f0.gradient)}</span><span class="mono">8 dB ${f3(c.f8.gradient)}</span></li>
        <li><span class="arm">Weight set to 0</span><span class="mono">0 dB ${f3(c.f0.foj_no_bc)}</span><span class="mono">8 dB not run</span></li>
        <li><span class="arm">Field of junctions minus gradient</span><span class="mono">0 dB ${signed(c.diff0)}</span><span class="mono">8 dB ${signed(c.diff8)}</span></li>
      </ul>
      <dl class="pair-list mono small">
        <dt>F values</dt><dd>results/primary.json#/by_psnr/0/foj/per_image_f/${k}</dd>
        <dt>Map file</dt><dd>${c.maps.foj_0.npy}</dd>
        <dt>Map sha256</dt><dd class="hash">${c.maps.foj_0.npy_sha256}</dd>
      </dl>`;
  }

  function compareHtml(a: Case, b: Case): string {
    if (a.id === b.id) return `<p>Pick a different image to compare with ${label(a)}.</p>`;
    const d = (x: number, y: number): string => signed(x - y);
    return `<h4 class="rows-h" id="compare-cap">${label(a)} against ${label(b)}, 0 dB</h4>
      <ul class="frows">
        <li><span class="arm">Field of junctions</span><span class="mono">${f3(a.f0.foj)} against ${f3(b.f0.foj)}</span><span class="mono">gap ${d(a.f0.foj, b.f0.foj)}</span></li>
        <li><span class="arm">Tuned gradient</span><span class="mono">${f3(a.f0.gradient)} against ${f3(b.f0.gradient)}</span><span class="mono">gap ${d(a.f0.gradient, b.f0.gradient)}</span></li>
        <li><span class="arm">Minus gradient</span><span class="mono">${signed(a.diff0)} against ${signed(b.diff0)}</span><span class="mono">gap ${d(a.diff0, b.diff0)}</span></li>
      </ul>
      <p id="compare-line">${label(a)}: the field of junctions ${a.diff0 > 0 ? "beat" : a.diff0 < 0 ? "trailed" : "tied"} the gradient; ${label(b)}: it ${b.diff0 > 0 ? "beat" : b.diff0 < 0 ? "trailed" : "tied"} it.</p>`;
  }

  function update(): void {
    const a = byId.get(state.selected)!;
    const b = byId.get(state.compare)!;
    strip.querySelectorAll<HTMLButtonElement>(".frame").forEach((btn) => btn.setAttribute("aria-pressed", String(btn.dataset.case === state.selected)));
    strip.querySelectorAll<HTMLLIElement>("li").forEach((li) => { li.hidden = state.filter !== "all" && li.dataset.cat !== state.filter; });
    app.querySelectorAll<HTMLButtonElement>("[data-filter]").forEach((btn) => btn.setAttribute("aria-pressed", String(btn.dataset.filter === state.filter)));
    evidence.innerHTML = evidenceHtml(a);
    pick.value = b.id;
    compareOut.innerHTML = compareHtml(a, b);
    drawChart();
    save();
  }

  const visibleIds = (): string[] => data.cases.filter((c) => state.filter === "all" || c.category === state.filter).map((c) => c.id);
  const step = (dir: number): void => {
    const ids = visibleIds();
    const i = ids.indexOf(state.selected);
    state.selected = ids[(i < 0 ? 0 : i + dir + ids.length) % ids.length];
    update();
  };

  strip.addEventListener("click", (e) => {
    const btn = (e.target as HTMLElement).closest<HTMLButtonElement>(".frame");
    if (btn?.dataset.case) { state.selected = btn.dataset.case; update(); }
  });
  app.querySelectorAll<HTMLButtonElement>("[data-filter]").forEach((btn) => btn.addEventListener("click", () => {
    state.filter = btn.dataset.filter!;
    if (!visibleIds().includes(state.selected)) state.selected = visibleIds()[0];
    update();
  }));
  app.querySelector("#prev")!.addEventListener("click", () => step(-1));
  app.querySelector("#next")!.addEventListener("click", () => step(1));
  pick.addEventListener("change", () => { state.compare = pick.value; update(); });

  const playback = new Playback(order.length, 700, (i) => { state.selected = order[i].id; update(); }, (s) => {
    playState.textContent = s;
    playBtn.textContent = s === "playing" ? "Pause" : "Play through in chart order";
  });
  playBtn.hidden = reducedMotion.matches;
  if (reducedMotion.matches) playState.textContent = "step with Previous and Next";
  playBtn.addEventListener("click", () => {
    if (playState.textContent === "playing") { playback.pause(); return; }
    state.filter = "all";
    if (playState.textContent === "done") playback.reset();
    playback.play();
  });

  app.querySelector("#export")!.addEventListener("click", () => {
    const a = byId.get(state.selected)!;
    const b = byId.get(state.compare)!;
    downloadJson(`foj-case-${a.id}.json`, {
      kind: "foj case record",
      stamp: "three-wedge junction",
      selected: { id: a.id, f0: a.f0, f8: a.f8, diff0: a.diff0, diff8: a.diff8, map_npy: a.maps.foj_0.npy, map_sha256: a.maps.foj_0.npy_sha256 },
      compared_with: { id: b.id, f0: b.f0, diff0: b.diff0 },
      settings: data.settings,
    }, data, ["C1", "C2", "C3", "C10"]);
  });

  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  app.hidden = true;
  try {
    const data = (await loadData()) as Data;
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
