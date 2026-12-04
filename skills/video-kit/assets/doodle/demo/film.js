function createDoodleTimeline() {
  const byId = id => document.getElementById(id);
  const art = byId("art");
  const moving = byId("live");
  const camera = byId("paper-world");
  const svg = (name, attrs, parent) => {
    const node = document.createElementNS("http://www.w3.org/2000/svg", name);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    parent.appendChild(node);
    return node;
  };
  const clamp = value => Math.min(1, Math.max(0, value));
  const smooth = value => {
    const p = clamp(value);
    return p * p * (3 - 2 * p);
  };
  const lerp = (a, b, fraction) => a + (b - a) * fraction;
  const opacity = (node, value) => node.setAttribute("opacity", value);
  function illustrationLayers(shapes, parent) {
    const layer = svg("g", { opacity: 0 }, parent);
    for (const { d, fill = "none", stroke = "none" } of shapes) {
      svg("path", { d, fill, stroke, "stroke-width": 1.35, "stroke-linecap": "round", "stroke-linejoin": "round" }, layer);
    }
    return layer;
  }

  const groups = new Map();
  const scenery = [];
  const sceneParts = new Map();
  const marks = doodleMarks.map(({ group, stroke, start, end }) => {
    if (!groups.has(group.id)) {
      const root = svg("g", {}, art);
      groups.set(group.id, root);
      if (group.scenery) scenery.push({ layer: illustrationLayers(group.scenery, root), end });
    }
    const root = groups.get(group.id);
    if (stroke.part && !sceneParts.has(stroke.part)) sceneParts.set(stroke.part, svg("g", {}, root));
    const parent = sceneParts.get(stroke.part) ?? root;
    const wash = stroke.fill && svg("path", { d: stroke.d, class: "wash", fill: stroke.fill, opacity: 0 }, parent);
    const shading = stroke.shading && illustrationLayers(stroke.shading, parent);
    const ink = svg("path", {
      id: stroke.id ?? `${group.id}-mark-${root.querySelectorAll(".ink").length}`,
      d: stroke.d,
      class: `ink ${group.className ?? ""} ${stroke.detail ? "fine" : ""}`,
      "stroke-width": stroke.detail ? 1.5 : group.width
    }, parent);
    const length = ink.getTotalLength();
    return { start, end, ink, wash, shading, length };
  });
  const cloud = sceneParts.get("cloud");
  const flame = sceneParts.get("flame");
  const smokeLine = sceneParts.get("smoke");
  const wave = sceneParts.get("wave");
  const speech = groups.get("speech");
  const trail = byId("trail");
  const trailLength = trail.getTotalLength();
  const smoke = Array.from({ length: 6 }, () => svg("path", {
    d: "M-20 5Q-9-8 0-1Q11 7 20-5",
    fill: "none", stroke: "#8e9f98", "stroke-linecap": "round", "stroke-width": 5
  }, moving));
  const sparks = Array.from({ length: 6 }, () => svg("circle", { fill: "#e76f41", r: 2.9 }, moving));
  const route = Array.from({ length: 7 }, () => svg("circle", { fill: "#45b9a0", r: 5 }, moving));
  const hand = byId("hand");
  const handAngle = byId("hand-angle");
  const drawEnd = Object.fromEntries(doodleArt.map(({ id, end }) => [id, end]));

  function frameCamera(time) {
    const nextIndex = doodleCamera.findIndex(key => key.t > time);
    const last = doodleCamera.at(-1);
    const a = nextIndex < 0 ? last : doodleCamera[nextIndex - 1];
    const b = nextIndex < 0 ? last : doodleCamera[nextIndex];
    const p = a === b ? 0 : smooth((time - a.t) / (b.t - a.t));
    camera.setAttribute("transform", `translate(480 270) scale(${lerp(a.scale, b.scale, p)}) translate(${-lerp(a.x, b.x, p)} ${-lerp(a.y, b.y, p)})`);
  }

  function frameInk(time) {
    for (const { layer, end } of scenery) opacity(layer, smooth((time - end) / .55));
    for (const { start, end, ink, wash, shading, length } of marks) {
      const p = clamp((time - start) / (end - start));
      opacity(ink, p > 0 ? 1 : 0);
      ink.style.strokeDasharray = p === 1 ? "none" : `${length} ${length + 1}`;
      ink.style.strokeDashoffset = length * (1 - p);
      if (wash) opacity(wash, smooth((time - end) / .32));
      if (shading) opacity(shading, smooth((time - end - .05) / .30));
    }
  }

  function frameHand(time) {
    const contact = marks.find(mark => time >= mark.start && time <= mark.end);
    const next = marks.find(mark => mark.start > time);
    const prev = marks.findLast(mark => mark.end < time);
    if (contact) {
      const p = clamp((time - contact.start) / (contact.end - contact.start));
      const point = contact.ink.getPointAtLength(contact.length * p);
      hand.setAttribute("transform", `translate(${point.x} ${point.y})`);
      handAngle.setAttribute("transform", `rotate(${2.8 * Math.sin(time * 5)})`);
      opacity(hand, 1);
    } else if (prev && next && next.start - prev.end < .32) {
      const from = prev.ink.getPointAtLength(prev.length);
      const to = next.ink.getPointAtLength(0);
      const p = smooth((time - prev.end) / (next.start - prev.end));
      hand.setAttribute("transform", `translate(${lerp(from.x, to.x, p)} ${lerp(from.y, to.y, p) - 9 * Math.sin(Math.PI * p)})`);
      handAngle.setAttribute("transform", `rotate(${2.8 * Math.sin(time * 5)})`);
      opacity(hand, 1);
    } else if (prev && time < prev.end + .23 && time - prev.end <= (next ? (next.start - prev.end) / 2 : .23)) {
      const from = prev.ink.getPointAtLength(prev.length);
      const p = smooth((time - prev.end) / .23);
      hand.setAttribute("transform", `translate(${from.x + p * 46} ${from.y + p * 178})`);
      handAngle.setAttribute("transform", "rotate(3)");
      opacity(hand, 1 - p);
    } else if (next && time > next.start - .20) {
      const to = next.ink.getPointAtLength(0);
      const p = smooth((next.start - time) / .20);
      hand.setAttribute("transform", `translate(${to.x + p * 36} ${to.y + p * 138})`);
      handAngle.setAttribute("transform", "rotate(3)");
      opacity(hand, 1 - p);
    } else {
      opacity(hand, 0);
      hand.removeAttribute("transform");
      handAngle.removeAttribute("transform");
    }
    hand.dataset.contact = contact ? contact.ink.id : "";
  }

  function frameMotion(time) {
    const hikerTime = Math.max(0, time - drawEnd.hiker);
    const fireTime = Math.max(0, time - drawEnd.campfire);
    const speechTime = Math.max(0, time - drawEnd.speech);
    wave.setAttribute("transform", `rotate(${11 * Math.sin(hikerTime * 8) * smooth(hikerTime / .26)} 251 232)`);
    cloud.setAttribute("transform", `translate(0 ${-5 * Math.sin(Math.max(0, time - drawEnd.thought) * 2.6)})`);
    flame.setAttribute("transform", `translate(1103 419) scale(${1 + .035 * Math.sin(fireTime * 13)} ${1 + .085 * Math.sin(fireTime * 10)}) translate(-1103 -419)`);
    opacity(smokeLine, 1 - .85 * smooth(fireTime / .75));
    speech.setAttribute("transform", `translate(2052 324) scale(${1 + .028 * Math.sin(speechTime * 5)}) translate(-2052 -324)`);

    smoke.forEach((curl, index) => {
      const age = fireTime - index * .34;
      const p = (Math.max(0, age) % 2.04) / 2.04;
      const sway = 23 * Math.sin(p * Math.PI * 2 + index * .68);
      curl.setAttribute("transform", `translate(${1100 + sway} ${326 - p * 176}) scale(${.45 + p * 1.0})`);
      opacity(curl, age > 0 ? Math.sin(p * Math.PI) * .64 : 0);
    });
    sparks.forEach((spark, index) => {
      const age = fireTime - index * .18;
      const p = (Math.max(0, age) % 1.08) / 1.08;
      spark.setAttribute("cx", 1105 + p * (index - 2.5) * 17);
      spark.setAttribute("cy", 357 - p * (47 + index * 4));
      opacity(spark, age > 0 ? Math.sin(p * Math.PI) * .83 : 0);
    });
    route.forEach((dot, index) => {
      const age = time - drawEnd.route - index * .20;
      const p = (Math.max(0, age) % 1.76) / 1.76;
      const point = trail.getPointAtLength(trailLength * p);
      dot.setAttribute("cx", point.x);
      dot.setAttribute("cy", point.y);
      opacity(dot, age > 0 ? Math.sin(p * Math.PI) : 0);
    });
  }

  function frame(time) {
    frameCamera(time);
    frameInk(time);
    frameMotion(time);
    frameHand(time);
    opacity(byId("closing"), smooth((time - 21.15) / .55));
  }

  frame(0);
  const timeline = gsap.timeline({ paused: true });
  const playhead = {
    currentTime: 0,
    time(value) {
      if (value === undefined) return this.currentTime;
      this.currentTime = Math.round(value * 1000000) / 1000000;
      frame(this.currentTime);
    }
  };
  // GSAP sets the playhead even when seek() suppresses timeline callbacks.
  timeline.to(playhead, { time: doodleDuration, duration: doodleDuration, ease: "none" }, 0);
  return timeline;
}
