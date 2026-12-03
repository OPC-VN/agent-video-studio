function makeZoomTimeline() {
  const board = document.querySelector("#board");
  const timeline = gsap.timeline({ paused: true });
  // Each crop is x, y, width and height in world coordinates, all at 16:9.
  const views = {
    overview: "0 0 3200 1800",
    receive: "-20 546 1248 702",
    check: "980 546 1248 702",
    deliver: "1980 546 1248 702",
  };
  const camera = [
    [1.1, 1.3, "receive"],
    [5.6, 1.5, "check"],
    [9.05, 1.25, "overview"],
    [10.7, 1.4, "deliver"],
    [15.2, 1.4, "overview"],
  ];

  for (const [start, duration, view] of camera) {
    timeline.to(board, { attr: { viewBox: views[view] }, duration, ease: "power2.inOut" }, start);
  }

  timeline.to("#overview-title", { opacity: 0, duration: 0.45 }, 1.1);
  timeline.to("#overview-title", { opacity: 1, duration: 0.35 }, 9.92);
  timeline.to("#overview-title", { opacity: 0, duration: 0.45 }, 10.7);
  timeline.to("#overview-title", { opacity: 1, duration: 0.4 }, 16.2);

  const labels = [
    ["overview", 0, 1.05],
    ["receive", 2.35, 5.5],
    ["check", 7.0, 8.95],
    ["deliver", 12.05, 15.05],
    ["wrap", 16.6, 19],
  ];
  timeline.set(".screen-label", { opacity: 0 }, 0);
  for (const [label, start, end] of labels) {
    const selector = `#caption-${label}`;
    timeline.to(selector, { opacity: 1, duration: 0.18 }, start);
    if (end < 19) {
      timeline.to(selector, { opacity: 0, duration: 0.18 }, end - 0.18);
    }
  }

  timeline.to("#receive-signal", { strokeDashoffset: 0, duration: 1.05 }, 2.8);
  timeline.to("#receive-dot", { opacity: 1, duration: 0.16 }, 2.8);
  timeline.to("#receive-dot", { attr: { cx: 552 }, duration: 1.02, ease: "none" }, 2.95);
  timeline.to("#receive-dot", { opacity: 0, duration: 0.16 }, 3.97);
  addAtlasFrames(timeline, "#queue-indicator", {
    frameWidth: 24, frameDurationsMs: [240, 240, 480], startMs: 2750, endMs: 5510,
  });

  timeline.set("#hold-node", { opacity: 0.52 }, 0);
  timeline.to("#hold-node", { opacity: 1, duration: 0.35, yoyo: true, repeat: 1 }, 7.25);
  timeline.to("#check-signal", { strokeDashoffset: 0, duration: 0.74 }, 8.0);

  timeline.set("#receipt-node", { opacity: 0.5 }, 0);
  timeline.to("#deliver-signal", { strokeDashoffset: 0, duration: 1.15 }, 12.6);
  timeline.to("#receipt-node", { opacity: 1, duration: 0.45 }, 13.65);
  timeline.to("#final-route", { strokeDashoffset: 0, duration: 0.8 }, 16.65);

  return timeline;
}
