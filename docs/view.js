// Drag-to-look viewer. Each arena is six 90 degree renders used as a cube map. Axes are Unity's: x right, y up, z ahead of the player.
(() => {
  const FOV = 80, view = document.querySelector(".view"), cv = document.getElementById("gl"), lc = document.getElementById("lines"), status = document.getElementById("status");
  const tabs = [...document.querySelectorAll("[data-arena]")], orbBtn = document.getElementById("orbs"), fsBtn = document.getElementById("full");
  const gl = cv.getContext("webgl", { antialias: false }), g2 = lc.getContext("2d");
  const name = { abyss: "Abyss", sugarcloud: "Sugar Cloud", starship: "Starship Deck" };
  let cur = "", yaw = 0, pitch = 0, tex = {}, orbs = null, showOrbs = false, idle = !matchMedia("(prefers-reduced-motion:reduce)").matches, dirty = true, last = 0;
  const poster = a => { view.style.backgroundImage = `url(img/${{ abyss: "abyss", sugarcloud: "sugar_cloud", starship: "starship" }[a]}_forward.jpg)`; };
  const press = () => tabs.forEach(b => b.setAttribute("aria-pressed", b.dataset.arena === cur));

  if (!gl) {                                                   // no WebGL: the still picture and the tabs still work
    cv.style.display = "none"; orbBtn.hidden = true; status.textContent = "This browser cannot show the 360 view, so here is a still picture.";
    const show = a => { cur = a; poster(a); press(); }; tabs.forEach(b => b.onclick = () => show(b.dataset.arena)); document.querySelectorAll("[data-look]").forEach(b => b.addEventListener("click", () => show(b.dataset.look))); show("abyss"); return;
  }
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; }, pr = gl.createProgram();
  gl.attachShader(pr, sh(gl.VERTEX_SHADER, "attribute vec2 p;varying vec2 q;void main(){q=p;gl_Position=vec4(p,0.,1.);}"));
  gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, "precision highp float;varying vec2 q;uniform samplerCube t;uniform vec3 f,r,u;uniform vec2 k;void main(){gl_FragColor=textureCube(t,f+q.x*k.x*r+q.y*k.y*u);}"));
  gl.linkProgram(pr); gl.useProgram(pr); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, "p"); gl.vertexAttribPointer(gl.getAttribLocation(pr, "p"), 2, gl.FLOAT, false, 0, 0);
  const U = n => gl.getUniformLocation(pr, n), uf = U("f"), ur = U("r"), uu = U("u"), uk = U("k");

  const face = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
  async function load(a, size) {
    const im = await Promise.all([0, 1, 2, 3, 4, 5].map(k => face(`pano/${a}/${size}/${k}.jpg`))), t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_CUBE_MAP, t); im.forEach((i, k) => gl.texImage2D(gl.TEXTURE_CUBE_MAP_POSITIVE_X + k, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, i));
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_CUBE_MAP, k, v);
    if (tex[a]) gl.deleteTexture(tex[a].t); tex[a] = { t, size }; dirty = true;
  }
  async function show(a) {
    cur = a; press(); poster(a); yaw = pitch = 0; dirty = true;
    const small = navigator.connection && navigator.connection.saveData;
    try {
      if (!tex[a]) { status.textContent = `Loading ${name[a]}`; cv.style.opacity = 0; await load(a, 1024); }
      if (cur === a) { status.textContent = ""; cv.style.opacity = 1; }
      if (!small && tex[a].size < 2048) await load(a, 2048);
    } catch (e) { if (cur === a && !tex[a]) status.textContent = `The ${name[a]} view did not load. Reload the page to try again.`; }
  }
  function draw(now) {
    requestAnimationFrame(draw); const dt = Math.min(now - last, 50); last = now;
    if (idle && tex[cur] && scrollY < view.offsetTop + view.offsetHeight) { yaw += dt * 5e-5; dirty = true; }
    const d = Math.min(devicePixelRatio || 1, 2), w = Math.round(view.clientWidth * d), h = Math.round(view.clientHeight * d);
    if (cv.width !== w || cv.height !== h) { cv.width = lc.width = w; cv.height = lc.height = h; dirty = true; }
    if (!dirty) return; dirty = false; g2.clearRect(0, 0, w, h); if (!tex[cur]) return;
    const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), f = [sy * cp, sp, cy * cp], r = [cy, 0, -sy], u = [-sy * sp, cp, -cy * sp], ky = Math.tan(FOV * Math.PI / 360), kx = ky * w / h;
    gl.viewport(0, 0, w, h); gl.bindTexture(gl.TEXTURE_CUBE_MAP, tex[cur].t); gl.uniform3fv(uf, f); gl.uniform3fv(ur, r); gl.uniform3fv(uu, u); gl.uniform2f(uk, kx, ky); gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (!showOrbs || !orbs) return;
    const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
    for (const pass of [[6 * d, "rgba(10,12,18,.55)"], [2.5 * d, "#fff"]]) {
      g2.lineWidth = pass[0]; g2.strokeStyle = pass[1]; g2.lineJoin = "round"; g2.beginPath();
      for (const l of orbs) { let pen = false; for (const p of l) { const v = [p[0], p[1] - 1.68, p[2]], z = dot(v, f); if (z < .1) { pen = false; continue; } const x = w / 2 * (1 + dot(v, r) / z / kx), y = h / 2 * (1 - dot(v, u) / z / ky); pen ? g2.lineTo(x, y) : g2.moveTo(x, y); pen = true; } }
      g2.stroke();
    }
  }
  let px = 0, py = 0;
  cv.addEventListener("pointerdown", e => { idle = false; px = e.clientX; py = e.clientY; cv.setPointerCapture(e.pointerId); cv.classList.add("drag"); });
  cv.addEventListener("pointermove", e => { if (!cv.hasPointerCapture(e.pointerId)) return; const k = FOV * Math.PI / 180 / view.clientHeight; turn(-(e.clientX - px) * k, (e.clientY - py) * k); px = e.clientX; py = e.clientY; });
  for (const n of ["pointerup", "pointercancel"]) cv.addEventListener(n, () => cv.classList.remove("drag"));
  const turn = (a, b) => { yaw += a; pitch = Math.max(-1.55, Math.min(1.55, pitch + b)); dirty = true; };
  cv.addEventListener("keydown", e => { const m = { ArrowLeft: [-.12, 0], ArrowRight: [.12, 0], ArrowUp: [0, .12], ArrowDown: [0, -.12] }[e.key]; if (m) { idle = false; turn(...m); e.preventDefault(); } });
  tabs.forEach(b => b.onclick = () => show(b.dataset.arena));
  document.querySelectorAll("[data-look]").forEach(b => b.addEventListener("click", () => show(b.dataset.look)));
  orbBtn.onclick = async () => { showOrbs = !showOrbs; orbBtn.setAttribute("aria-pressed", showOrbs); if (showOrbs) { idle = false; yaw = 0; pitch = .1; if (!orbs) orbs = await (await fetch("orbs.json")).json(); } dirty = true; };
  if (view.requestFullscreen) fsBtn.onclick = () => document.fullscreenElement ? document.exitFullscreen() : view.requestFullscreen(); else fsBtn.hidden = true;
  document.addEventListener("fullscreenchange", () => { fsBtn.textContent = document.fullscreenElement ? "Exit full screen" : "Full screen"; dirty = true; });
  requestAnimationFrame(draw); show("abyss");
})();
