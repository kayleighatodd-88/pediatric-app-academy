"use strict";

const $ = id => document.getElementById(id);
const form = $("case-form");
const screen = $("film");
const WATERMARK = "SYNTHETIC - FOR EDUCATION ONLY";

const DEVICES = {
  ett: {
    label: "ETT", name: "Endotracheal tube", width: .008,
    variants: {
      mid: ["Mid-tracheal", "Below the thoracic inlet and above the carina with the neck neutral."],
      high: ["High tip", "Near the thoracic inlet."],
      right: ["Right main bronchus", "Below the carina, following the patient’s right main bronchus."]
    }
  },
  uvc: {
    label: "UVC", name: "Umbilical venous catheter", width: .0022, full: true,
    variants: {
      junction: ["IVC–right atrial junction", "Rises from the umbilicus through the liver. Aim the simulated tip at the IVC–right atrial junction near the diaphragm."],
      atrial: ["Right atrial tip", "The tip continues through the expected junction into the right atrium."],
      hepatic: ["Intrahepatic course", "The catheter ends within the liver before reaching the IVC."]
    }
  },
  uac: {
    label: "UAC", name: "Umbilical arterial catheter", width: .0021, full: true,
    variants: {
      high: ["High descending aorta", "The catheter dips into the pelvis and ascends the descending aorta. Typical high teaching range is T6–T9."],
      low: ["Low abdominal aorta", "The catheter makes the same pelvic turn. Local protocols define the acceptable low level."],
      middle: ["Visceral branch region", "The tip ends in the intervening abdominal aorta near major visceral branches."]
    }
  },
  ng: {
    label: "NG", name: "Nasogastric tube", width: .0032,
    variants: {
      gastric: ["Gastric body", "Trace the esophageal course below the diaphragm. The tip and the gastric side port should be distal to the gastroesophageal junction."],
      short: ["Distal esophagus", "The tip stops before the gastric lumen."],
      airway: ["Right bronchial tree", "The tube turns from the airway into the right main bronchus and courses into the right lung."]
    }
  },
  nj: {
    label: "NJ", name: "Nasojejunal tube", width: .003,
    full: true,
    variants: {
      jejunal: ["Proximal jejunum", "Trace from the stomach through the pylorus, then back across the midline through the duodenum and beyond the duodenojejunal flexure."],
      duodenal: ["Duodenal tip", "The tube passes the pylorus and stops before the duodenojejunal flexure."],
      coiled: ["Coiled in stomach", "The distal tube loops in the stomach without tracing the duodenal sweep."]
    }
  }
};

// Positions on the cropped built-in film. Vascular and airway landmarks
// that are indistinct on the base are approximate projected teaching marks.
const LANDMARKS = {
  inlet: ["Trachea at thoracic inlet", [.492, .088]],
  carina: ["Carina", [.499, .208]],
  cervicalAirway: ["Cervical airway at the upper image edge", null],
  bronchus: ["Patient’s right main bronchus", [.433, .260]],
  gej: ["Gastroesophageal junction", [.579, .403]],
  stomach: ["Gastric body", [.720, .453]],
  pylorus: ["Pylorus", [.621, .490]],
  duodenum: ["Duodenal sweep", [.438, .538]],
  dj: ["Duodenojejunal flexure", [.563, .557]],
  jejunum: ["Proximal jejunum", [.660, .601]],
  umbilicus: ["Umbilical entry", [.500, .614]],
  liver: ["Ductus venosus projection in liver", [.489, .450]],
  ivc: ["IVC–right atrial junction projection", [.468, .388]],
  iliac: ["Iliac artery turn in pelvis", [.564, .829]],
  aorticBifurcation: ["Aortic bifurcation projection", [.522, .661]],
  highAorta: ["Descending thoracic aorta, high UAC target", [.531, .326]]
};

// Anterior is on image left in the paired lateral teaching schematic.
const LATERAL_LANDMARKS = {
  cervicalAirway: [.482, 0], inlet: [.481, .094], carina: [.529, .220],
  gej: [.523, .397], stomach: [.403, .459],
  umbilicus: [.187, .613], liver: [.352, .456], ivc: [.503, .355],
  iliac: [.523, .806], aorticBifurcation: [.601, .679], highAorta: [.634, .304]
};

const between = (a, b, t) => a.map((value, index) => value + (b[index] - value) * t);
const offset = ([x, y], dx, dy) => [x + dx, y + dy];
const clamp = value => Math.min(1, Math.max(0, value));

function airway(inlet, carina) {
  return [between(inlet, carina, -inlet[1] / (carina[1] - inlet[1] || 1)), inlet];
}

function route(keys, points) {
  return { keys: keys.split(" "), points };
}

const ROUTES = {
  ett: {
    mid: route("inlet carina", (inlet, carina) => [...airway(inlet, carina), between(inlet, carina, .48)]),
    high: route("inlet carina", (inlet, carina) => [...airway(inlet, carina), between(inlet, carina, .10)]),
    right: route("inlet carina bronchus", (inlet, carina, bronchus) => [...airway(inlet, carina), carina, bronchus])
  },
  uvc: {
    junction: route("umbilicus liver ivc", (umbilicus, liver, ivc) => [...venousEntry(umbilicus, liver), ivc]),
    atrial: route("umbilicus liver ivc", (umbilicus, liver, ivc) => [...venousEntry(umbilicus, liver), ivc, between(liver, ivc, 1.55)]),
    hepatic: route("umbilicus liver ivc", (umbilicus, liver, ivc) => [...venousEntry(umbilicus, liver), offset(liver, (ivc[0] - liver[0]) * 1.25, .016)])
  },
  uac: {
    high: route("umbilicus iliac aorticBifurcation highAorta", (umbilicus, iliac, aorticBifurcation, highAorta) =>
      [...arterialEntry(umbilicus, iliac, aorticBifurcation), ...aorticCourse(aorticBifurcation, highAorta, 1)]),
    low: route("umbilicus iliac aorticBifurcation highAorta", (umbilicus, iliac, aorticBifurcation, highAorta) =>
      [...arterialEntry(umbilicus, iliac, aorticBifurcation), ...aorticCourse(aorticBifurcation, highAorta, .12)]),
    middle: route("umbilicus iliac aorticBifurcation highAorta", (umbilicus, iliac, aorticBifurcation, highAorta) =>
      [...arterialEntry(umbilicus, iliac, aorticBifurcation), ...aorticCourse(aorticBifurcation, highAorta, .36)])
  },
  ng: {
    gastric: route("inlet gej stomach", (inlet, gej, stomach) =>
      gastricCourse([inlet[0] + .018, 0], offset(inlet, .024, 0), gej, stomach)),
    short: route("inlet gej", (inlet, gej) => [enterEsophagus(inlet), between(offset(inlet, .020, 0), gej, .52), between(inlet, gej, .90)]),
    airway: route("inlet carina bronchus", (inlet, carina, bronchus) => [...airway(inlet, carina), carina, bronchus, between(carina, bronchus, 1.55)])
  },
  nj: {
    jejunal: route("inlet gej stomach pylorus duodenum dj jejunum", (inlet, gej, stomach, pylorus, duodenum, dj, jejunum) =>
      [...esophagus(inlet, gej), stomach, pylorus, duodenum, dj, jejunum]),
    duodenal: route("inlet gej stomach pylorus duodenum dj", (inlet, gej, stomach, pylorus, duodenum, dj) =>
      [...esophagus(inlet, gej), stomach, pylorus, duodenum, between(duodenum, dj, .44)]),
    coiled: route("inlet gej stomach pylorus", (inlet, gej, stomach, pylorus) =>
      [...esophagus(inlet, gej), stomach, offset(stomach, .020, .023), pylorus, between(pylorus, stomach, .46)])
  }
};

const LATERAL_ROUTES = {
  ett: {
    mid: route("cervicalAirway inlet carina", (entry, inlet, carina) => [
      entry,
      offset(between(entry, inlet, .53), -.004, 0),
      inlet,
      between(inlet, carina, .48)
    ])
  },
  uvc: {
    junction: route("umbilicus liver ivc", (entry, liver, ivc) => [
      offset(entry, -.14, .055), offset(entry, -.058, .015), entry,
      offset(between(entry, liver, .46), -.021, -.022), liver,
      offset(between(liver, ivc, .63), .013, .008), ivc
    ])
  },
  uac: {
    high: route("umbilicus iliac aorticBifurcation highAorta", (umbilicus, iliac, bifurcation, aorta) => {
      const entry = offset(umbilicus, .004, .012);
      return [
        offset(entry, -.14, .10), offset(entry, -.063, .032), entry,
        offset(between(entry, iliac, .46), .012, .037), iliac,
        offset(iliac, .064, -.022), bifurcation, ...aorticCourse(bifurcation, aorta, 1)
      ];
    })
  },
  ng: {
    gastric: route("inlet gej stomach", (inlet, gej, stomach) =>
      gastricCourse(offset(inlet, .035, -inlet[1]), offset(inlet, .060, 0), gej, stomach))
  }
};

function venousEntry(umbilicus, liver) {
  const span = Math.abs(umbilicus[1] - liver[1]);
  return [offset(umbilicus, -.32, .15), offset(umbilicus, -.15, .105),
    offset(umbilicus, -.046, .036), umbilicus,
    offset(between(umbilicus, liver, .37), -.14 * span, 0),
    offset(between(umbilicus, liver, .70), -.16 * span, 0), liver];
}

function arterialEntry(umbilicus, iliac, bifurcation) {
  const pelvicSpan = Math.abs(iliac[1] - umbilicus[1]);
  const side = Math.sign(iliac[0] - umbilicus[0]) || 1;
  const entry = offset(umbilicus, side * .010, .004);
  return [offset(umbilicus, -.28, .21), offset(umbilicus, -.13, .16),
    offset(umbilicus, -.063, .063), entry,
    offset(between(entry, iliac, .44), side * pelvicSpan * .080, 0),
    offset(between(entry, iliac, .80), side * pelvicSpan * .045, 0), iliac,
    offset(iliac, -side * pelvicSpan * .072, .003),
    offset(between(iliac, bifurcation, .38), -side * pelvicSpan * .11, 0),
    offset(between(iliac, bifurcation, .75), -side * pelvicSpan * .067, 0),
    bifurcation];
}

function aorticCourse(bifurcation, highAorta, length) {
  const point = t => offset(between(bifurcation, highAorta, t),
    Math.abs(bifurcation[1] - highAorta[1]) * .036 * Math.sin(2 * Math.PI * t), 0);
  return length === 1
    ? [point(.28), point(.59), point(.84), highAorta]
    : [point(length / 2), point(length)];
}

function enterEsophagus(inlet) {
  return offset(inlet, .035, -inlet[1]);
}

function esophagus(inlet, gej) {
  return [enterEsophagus(inlet), between(offset(inlet, .024, 0), gej, .46),
    between(offset(inlet, .020, 0), gej, .77), gej];
}

function gastricCourse(entry, inlet, gej, stomach) {
  const dx = (stomach[0] - gej[0]) * .23;
  const dy = (stomach[1] - gej[1]) * .44;
  const midEsophagus = offset(inlet, (inlet[0] - entry[0]) * .9, (gej[1] - inlet[1]) * .51);
  return [entry, inlet,
    ...sampleCubic(inlet, midEsophagus, offset(gej, -dx, -dy), gej),
    ...sampleCubic(gej, offset(gej, dx, dy), between(gej, stomach, .71), stomach)];
}

function sampleCubic(start, first, second, end) {
  return [.25, .5, .75, 1].map(t => between(
    between(between(start, first, t), between(first, second, t), t),
    between(between(first, second, t), between(second, end, t), t), t));
}

const state = { base: null, devices: [], selected: null, editing: false, marking: false, nextId: 1, generationEnabled: false, busy: false, loadId: 0 };

function readCase() {
  return Object.fromEntries(Array.from(new FormData(form), ([key, value]) => [key, value.trim()]));
}

function makePrompt(spec) {
  const field = spec.field === "full"
    ? "Include chest, abdomen, and pelvis to show the complete relevant device field."
    : spec.view === "Lateral"
      ? "Include the thoracic inlet, anterior sternum, posterior costophrenic recesses, and just below the diaphragm."
      : "Include the thoracic inlet, both lung apices, both costophrenic angles, and just below the diaphragm.";
  const findings = spec.findings ? `Requested visible findings: ${spec.severity ? spec.severity + " severity. " : ""}${spec.findings}`
    : "Use age-appropriate anatomy. Do not invent findings from the diagnosis name.";
  return [
    "Create a new wholly synthetic grayscale pediatric radiograph for clinician education.",
    `Age: ${spec.age}. Projection: ${spec.view}.`,
    field,
    spec.diagnosis && `Fictional case context: ${spec.diagnosis}.`,
    findings,
    spec.context && `Additional fictional context: ${spec.context}.`,
    spec.view === "Lateral" ? "Show a true side profile with the sternum anterior to the spine." : "Use frontal radiograph orientation with patient right on viewer left.",
    "The base film must contain no lines, tubes, leads, hardware, text, side markers, or identifiers. Editable devices and the teaching watermark will be added separately.",
    "Show only the specified findings. Use realistic radiographic attenuation, soft-tissue contrast, fine detector grain, and age-appropriate anatomy. Do not reconstruct or imitate an individual patient."
  ].filter(Boolean).join("\n");
}

const variant = device => DEVICES[device.type].variants[device.variant];
const selected = () => state.devices.find(device => device.id === state.selected);
const combinedHeight = height => height + Math.max(42, Math.round(height * .042));

function activeRoutes(type) {
  return (state.base?.spec.view === "Lateral" ? LATERAL_ROUTES : ROUTES)[type] ?? {};
}

function presetPoints(type, key) {
  const landmarks = state.base.landmarks;
  const { keys, points } = activeRoutes(type)[key];
  return points(...keys.map(name => landmarks[name])).map(point => point.map(clamp));
}

function missingLandmarks(type, key) {
  return (activeRoutes(type)[key]?.keys ?? []).filter(name => !state.base?.landmarks[name]);
}

function defaultVariant(type) {
  return Object.keys(DEVICES[type].variants)[0];
}

function strokeCourse(ctx, points, width, color, external = false) {
  ctx.beginPath();
  const [first, second] = points;
  if (external) {
    // Extend the external tubing only. Match the tangent at the existing start.
    const [x, y] = first;
    const dx = second[0] - x;
    const dy = second[1] - y;
    const span = x + 24;
    const tangent = dx > 0 ? Math.min(.8, span / (2 * dx)) : 0;
    const leadY = y - dy * tangent;
    ctx.moveTo(-24, leadY);
    ctx.bezierCurveTo(-24 + span * .30, leadY, x - dx * tangent, leadY, x, y);
  } else {
    ctx.moveTo(...first);
  }
  for (let i = 1; i < points.length; i += 1) {
    const [x0, y0] = points[i - 1];
    const [x1, y1] = points[i];
    const [px, py] = points[i - 2] || points[i - 1];
    const [nx, ny] = points[i + 1] || points[i];
    ctx.bezierCurveTo(x0 + (x1 - px) * .12, y0 + (y1 - py) * .12,
      x1 - (nx - x0) * .12, y1 - (ny - y0) * .12, x1, y1);
  }
  ctx.lineWidth = width;
  ctx.strokeStyle = color;
  ctx.stroke();
}

function tubeWall(points, distance) {
  return points.map(([x, y], i) => {
    const [px, py] = points[Math.max(0, i - 1)];
    const [nx, ny] = points[Math.min(points.length - 1, i + 1)];
    const length = Math.hypot(nx - px, ny - py) || 1;
    return [x - distance * (ny - py) / length, y + distance * (nx - px) / length];
  });
}

function drawDevice(ctx, device, width, height) {
  const points = device.points.map(([x, y]) => [x * width, y * height]);
  const gauge = DEVICES[device.type].width * width;
  if (device.type === "ett") {
    strokeCourse(ctx, points, gauge, "rgba(223,223,223,.07)");
    strokeCourse(ctx, tubeWall(points, -.46 * gauge), gauge * .17, "rgba(238,238,238,.28)");
    strokeCourse(ctx, tubeWall(points, .46 * gauge), gauge * .24, "rgba(246,246,246,.60)");
    return;
  }
  if (device.type === "uvc" || device.type === "uac") {
    const external = state.base.extendUmbilicalTubing;
    strokeCourse(ctx, points, gauge * 1.55, "rgba(219,219,219,.10)", external);
    strokeCourse(ctx, points, gauge * .81, "rgba(229,229,229,.33)", external);
    return;
  }
  strokeCourse(ctx, points, gauge * 1.5, "rgba(228,228,228,.15)");
  strokeCourse(ctx, points, gauge * .74, "rgba(242,242,242,.66)");
}

function drawFilm(canvas) {
  const { image, sourceHeight } = state.base;
  const scale = Math.min(1, 2400 / Math.max(image.naturalWidth, sourceHeight));
  const width = Math.round(image.naturalWidth * scale);
  const height = Math.round(sourceHeight * scale);
  const total = combinedHeight(height);
  if (canvas.width !== width) canvas.width = width;
  if (canvas.height !== total) canvas.height = total;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#08090a";
  ctx.fillRect(0, 0, width, total);
  ctx.drawImage(image, 0, 0, image.naturalWidth, sourceHeight, 0, 0, width, height);
  ctx.save();
  ctx.beginPath();
  ctx.rect(0, 0, width, height);
  ctx.clip();
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  for (const device of state.devices) drawDevice(ctx, device, width, height);
  ctx.restore();
  ctx.fillStyle = "#e5e7e9";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.font = `600 ${Math.max(13, Math.round(width * .022))}px system-ui, sans-serif`;
  const footer = state.base.schematic ? `LATERAL SCHEMATIC · ${WATERMARK}` : WATERMARK;
  ctx.fillText(footer, width / 2, (height + total) / 2, width * .91);
  return height / total;
}

function updateHandle(handle, point, ratio) {
  handle.style.left = `${point[0] * 100}%`;
  handle.style.top = `${point[1] * ratio * 100}%`;
}

function filmPoint(event, ratio) {
  const rect = screen.getBoundingClientRect();
  return [clamp((event.clientX - rect.left) / rect.width),
    clamp((event.clientY - rect.top) / (rect.height * ratio))];
}

function makeHandle(point, ratio, label, className, movePoint) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = className;
  button.setAttribute("aria-label", label);
  updateHandle(button, point, ratio);
  const move = (x, y) => {
    point[0] = clamp(x);
    point[1] = clamp(y);
    movePoint();
    drawFilm(screen);
    updateHandle(button, point, ratio);
  };
  button.addEventListener("pointerdown", event => {
    button.setPointerCapture(event.pointerId);
    button.focus();
  });
  button.addEventListener("pointermove", event => {
    if (button.hasPointerCapture(event.pointerId)) move(...filmPoint(event, ratio));
  });
  button.addEventListener("keydown", event => {
    const keys = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
    if (!keys[event.key]) return;
    event.preventDefault();
    const [dx, dy] = keys[event.key];
    const step = event.shiftKey ? .012 : .003;
    move(point[0] + dx * step, point[1] + dy * step);
  });
  return button;
}

function drawHandles() {
  const box = $("handles");
  box.replaceChildren();
  if (!state.base) return;
  const ratio = state.base.renderRatio;
  if (state.marking) {
    const name = $("landmark-picker").value;
    const point = state.base.landmarks[name];
    if (point) {
      box.append(makeHandle(point, ratio, `Move landmark: ${LANDMARKS[name][0]}`, "handle landmark",
        updateAnchoredDevices));
    }
    return;
  }
  const device = selected();
  if (!state.editing || !device) return;
  device.points.forEach((point, index) => {
    const tip = index === device.points.length - 1;
    box.append(makeHandle(point, ratio, tip ? "Move tube tip" : `Move course point ${index + 1}`,
      tip ? "handle tip" : "handle", () => {
        device.adjustments[index] = point.map((value, axis) => value - device.anchorPoints[index][axis]);
      }));
  });
}

function updateAnchoredDevices() {
  for (const device of state.devices) {
    device.anchorPoints = presetPoints(device.type, device.variant);
    device.points = device.anchorPoints.map((point, index) =>
      point.map((value, axis) => clamp(value + (device.adjustments[index]?.[axis] ?? 0))));
  }
}

function updateLandmarkControls() {
  const ready = !!state.base && (state.base.spec.view !== "Lateral" || state.base.schematic);
  const picker = $("landmark-picker");
  const lateralOnly = picker.querySelector('option[value="cervicalAirway"]');
  lateralOnly.hidden = !state.base?.schematic;
  if (lateralOnly.hidden && picker.value === "cervicalAirway") picker.value = "inlet";
  $("mark-landmarks").disabled = !ready;
  $("mark-landmarks").setAttribute("aria-pressed", String(state.marking));
  $("landmark-controls").hidden = !state.marking || !ready;
  screen.classList.toggle("marking", state.marking);
  const mark = state.base?.landmarks[picker.value];
  $("landmark-help").textContent = mark
    ? "Click to replace the mark, or drag it. Arrow keys move a focused mark."
    : "Click the matching point on this film to place the mark.";
}

function render() {
  const device = selected();
  const list = $("device-list");
  list.replaceChildren();
  if (!state.devices.length) {
    const empty = document.createElement("li");
    empty.className = "muted small";
    empty.textContent = "No overlay devices on this film.";
    list.append(empty);
  }
  for (const entry of state.devices) {
    const li = document.createElement("li");
    const button = document.createElement("button");
    const label = document.createElement("span");
    const tip = document.createElement("small");
    label.textContent = DEVICES[entry.type].label;
    tip.textContent = variant(entry)[0];
    button.type = "button";
    button.setAttribute("aria-pressed", String(entry === device));
    button.append(label, tip);
    button.addEventListener("click", () => {
      state.selected = entry.id;
      state.marking = false;
      state.editing = false;
      render();
      list.querySelector('[aria-pressed="true"]')?.focus();
    });
    li.append(button);
    list.append(li);
  }
  $("device-editor").hidden = !device;
  if (device) {
    const placement = $("placement");
    placement.replaceChildren(...Object.entries(DEVICES[device.type].variants)
      .map(([key, item]) => {
        const option = new Option(item[0], key, false, key === device.variant);
        const supported = !!activeRoutes(device.type)[key];
        option.disabled = !supported || missingLandmarks(device.type, key).length > 0;
        if (!supported) option.textContent += " (frontal only)";
        else if (option.disabled) option.textContent += " (needs landmarks)";
        return option;
      }));
    $("placement-note").textContent = variant(device)[1];
    $("tip-note").value = device.note;
  }
  $("adjust").setAttribute("aria-pressed", String(state.editing));
  $("edit-help").hidden = !state.editing;
  const spec = state.base?.spec;
  const type = $("new-device").value;
  const blocked = !spec || (spec.view === "Lateral" && !state.base.schematic) ||
    !activeRoutes(type)[defaultVariant(type)] || (spec.field === "chest" && DEVICES[type].full);
  const missing = missingLandmarks(type, defaultVariant(type));
  $("add-device").disabled = blocked || missing.length > 0;
  $("device-requirements").textContent = blocked || !missing.length ? ""
    : `Mark on this film: ${missing.map(name => LANDMARKS[name][0]).join(", ")}.`;
  $("export").disabled = !state.base;
  $("export-notes").disabled = !state.base;
  $("generate").disabled = state.busy || !state.generationEnabled;
  $("generate").hidden = !state.generationEnabled;
  $("film-frame").hidden = !state.base;
  $("no-film").hidden = !!state.base;
  if (state.base) {
    $("film-description").textContent = state.base.label;
    state.base.renderRatio = drawFilm(screen);
  }
  updateLandmarkControls();
  drawHandles();
  updateCanvasStatus();
}

function updateCanvasStatus() {
  if (!state.base) return;
  const draft = readCase();
  const original = state.base.spec;
  const changed = Object.keys(draft).some(key => draft[key] !== original[key]);
  $("canvas-status").textContent = changed
    ? "Case fields changed. Generate or import a new base to apply them."
    : original.view === "Lateral" && !state.base.schematic ? "Lateral overlays are available on the paired teaching schematic."
    : original.field === "chest" && DEVICES[$("new-device").value].full ? "This device preset needs a chest, abdomen and pelvis film."
    : state.devices.length ? "Check every tip against this film before exporting." : "Add a device or export the film as shown.";
}

function addDevice(type, edit = true) {
  const key = defaultVariant(type);
  if (!activeRoutes(type)[key] || missingLandmarks(type, key).length) return;
  state.devices.push({ type, id: state.nextId++, variant: key, note: "", adjustments: [] });
  state.selected = state.devices.at(-1).id;
  state.marking = false;
  state.editing = edit;
  updateAnchoredDevices();
  if (edit) render();
}

async function loadBase(imageSource, spec, label, { fraction = 1, example = false, test = false, schematic = false } = {}) {
  const id = ++state.loadId;
  const image = new Image();
  image.src = imageSource;
  await image.decode();
  if (id !== state.loadId) return;
  const marks = schematic ? LATERAL_LANDMARKS
    : example ? Object.fromEntries(Object.entries(LANDMARKS)
      .filter(([, [, point]]) => point).map(([name, [, point]]) => [name, point])) : {};
  const landmarks = Object.fromEntries(Object.entries(marks).map(([name, point]) => [name, [...point]]));
  state.base = { image, sourceHeight: Math.floor(image.naturalHeight * fraction), spec, label, landmarks, schematic,
    extendUmbilicalTubing: example || schematic };
  state.devices = [];
  state.selected = null;
  state.editing = false;
  state.marking = false;
  if (test) {
    for (const type of ["uvc", "uac", "ett", "ng"]) addDevice(type, false);
  }
  render();
}

function fillExample() {
  form.elements.diagnosis.value = "Neonatal device positioning";
  form.elements.age.value = "Term newborn";
  form.elements.view.value = "AP supine";
  form.elements.field.value = "full";
  form.elements.findings.value = "Age-appropriate chest and abdominal anatomy for practicing device position.";
  form.elements.severity.value = "";
  form.elements.context.value = "";
}

async function loadExample(test = false) {
  fillExample();
  const label = test ? "Four-device test · Term newborn · AP supine" : "Synthetic example · Term newborn · AP supine";
  await loadBase("assets/neonatal-ap-demo.png", readCase(), label, { fraction: .966, example: true, test });
}

async function loadLateralExample() {
  fillExample();
  form.elements.view.value = "Lateral";
  await loadBase("assets/newborn-lateral-refined.png", readCase(),
    "Cross-table lateral schematic · Term newborn · Anterior left", { schematic: true, test: true });
}

async function setGenerationStatus() {
  const status = $("generator-status");
  if (!["localhost", "127.0.0.1"].includes(location.hostname)) {
    status.textContent = "Copy the prompt into an image generator, then import the film it makes. Imported films stay in this browser.";
    render();
    return;
  }
  try {
    const response = await fetch("api/status");
    if (!response.ok) throw new Error("Local generator service unavailable.");
    const data = await response.json();
    state.generationEnabled = data.available === true;
    status.textContent = state.generationEnabled
      ? "Generation sends the case text to the OpenAI Image API."
      : "Image API not configured. Use the example, or copy the prompt and import a synthetic film.";
  } catch {
    status.textContent = "Example and import mode. Start the local server to connect an image generator.";
  }
  render();
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  if (!state.generationEnabled || state.busy) return;
  const spec = readCase();
  const status = $("generator-status");
  const previousLoad = state.loadId;
  state.busy = true;
  render();
  status.textContent = "Generating a device-free base film…";
  try {
    const response = await fetch("api/generate", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ prompt: makePrompt(spec) })
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || "Image generation failed.");
    }
    const generatedFilm = await response.blob();
    if (state.loadId !== previousLoad) {
      status.textContent = "The preview was replaced while this request ran. Generate again to use the current case.";
      return;
    }
    const url = URL.createObjectURL(generatedFilm);
    try {
      await loadBase(url, spec, `Generated base · ${spec.age} · ${spec.view}`);
    } finally {
      URL.revokeObjectURL(url);
    }
    status.textContent = "Base film ready. Add or align the device paths.";
  } catch (error) {
    status.textContent = error.message;
  } finally {
    state.busy = false;
    render();
  }
});

form.addEventListener("input", updateCanvasStatus);
$("example").addEventListener("click", () => loadExample().catch(() => {
  $("canvas-status").textContent = "The example image could not be loaded.";
}));
$("copy-prompt").addEventListener("click", async () => {
  if (!form.reportValidity()) return;
  const prompt = makePrompt(readCase());
  try {
    await navigator.clipboard.writeText(prompt);
    $("generator-status").textContent = "Image prompt copied.";
  } catch {
    saveFile(new Blob([prompt], {type: "text/plain"}), "radiograph-image-prompt.txt");
    $("generator-status").textContent = "Image prompt downloaded.";
  }
});

$("import").addEventListener("change", async event => {
  const file = event.target.files[0];
  if (!file) return;
  event.target.value = "";
  if (!form.reportValidity()) return;
  if (!["image/png", "image/jpeg", "image/webp"].includes(file.type) || file.size > 25 * 1024 * 1024) {
    $("canvas-status").textContent = "Choose a PNG, JPEG, or WebP under 25 MB.";
    return;
  }
  const url = URL.createObjectURL(file);
  const spec = readCase();
  try {
    await loadBase(url, spec, `Imported base · ${spec.age} · ${spec.view}`);
  } catch {
    $("canvas-status").textContent = "The selected image could not be opened.";
  } finally {
    URL.revokeObjectURL(url);
  }
});

$("landmark-picker").replaceChildren(...Object.entries(LANDMARKS)
  .map(([name, [label]]) => new Option(label, name)));
$("mark-landmarks").addEventListener("click", () => {
  state.marking = !state.marking;
  state.editing = false;
  render();
  if (state.marking) $("landmark-picker").focus();
});
$("landmark-picker").addEventListener("change", () => {
  updateLandmarkControls();
  drawHandles();
});
screen.addEventListener("click", event => {
  if (!state.marking) return;
  const ratio = state.base.renderRatio;
  if (event.clientY > screen.getBoundingClientRect().top + screen.clientHeight * ratio) return;
  state.base.landmarks[$("landmark-picker").value] = filmPoint(event, ratio);
  updateAnchoredDevices();
  render();
});
$("four-device-test").addEventListener("click", () => loadExample(true).catch(() => {
  $("canvas-status").textContent = "The test image could not be loaded.";
}));
$("lateral-device-test").addEventListener("click", () => loadLateralExample().catch(() => {
  $("canvas-status").textContent = "The lateral schematic could not be loaded.";
}));

$("new-device").addEventListener("change", render);
$("add-device").addEventListener("click", () => addDevice($("new-device").value));
$("placement").addEventListener("change", event => {
  const device = selected();
  device.variant = event.target.value;
  device.note = "";
  device.adjustments = [];
  updateAnchoredDevices();
  render();
});
$("tip-note").addEventListener("input", event => { selected().note = event.target.value.trim(); });
$("adjust").addEventListener("click", () => {
  state.marking = false;
  state.editing = !state.editing;
  render();
  if (state.editing) $("handles").lastElementChild?.focus();
});
$("remove").addEventListener("click", () => {
  state.devices = state.devices.filter(entry => entry !== selected());
  state.selected = state.devices[0]?.id ?? null;
  state.editing = false;
  render();
  $("new-device").focus();
});

function saveFile(blob, name) {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.download = name;
  anchor.href = url;
  anchor.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function filenameStem() {
  if (state.base.schematic) return "newborn-lateral-schematic";
  return (state.base.spec.diagnosis || "pediatric-radiograph")
    .toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 64) || "pediatric-radiograph";
}

$("export").addEventListener("click", () => {
  const exportCanvas = document.createElement("canvas");
  drawFilm(exportCanvas);
  const filename = `synthetic-${filenameStem()}.png`;
  exportCanvas.toBlob(blob => {
    if (blob) saveFile(blob, filename);
  }, "image/png");
});
$("export-notes").addEventListener("click", () => {
  const caseSpec = state.base.spec;
  const lines = [
    WATERMARK,
    state.base.schematic && "Cross-table lateral teaching schematic. Anterior is on image left.",
    caseSpec.diagnosis && `Teaching topic: ${caseSpec.diagnosis}`,
    `Age: ${caseSpec.age}`,
    `View: ${caseSpec.view}`,
    `Intended findings: ${caseSpec.findings || "Unspecified"}`,
    caseSpec.severity && `Severity: ${caseSpec.severity}`,
    caseSpec.context && `Teaching context: ${caseSpec.context}`,
    "Simulated devices:",
    ...(state.devices.length ? state.devices.map(device => `- ${DEVICES[device.type].label}: ${device.note || variant(device)[0]}`) : ["- None"]),
    "Review the rendered anatomy, findings and device courses before teaching."
  ].filter(Boolean);
  saveFile(new Blob([lines.join("\n") + "\n"], {type: "text/plain"}), `synthetic-${filenameStem()}-notes.txt`);
});

// Example buttons stay hidden while their base films are missing from assets/.
loadExample().catch(() => {
  $("film-description").textContent = "The example films have not been added yet.";
  $("example").hidden = $("four-device-test").hidden = true;
});
const lateralCheck = new Image();
lateralCheck.onerror = () => { $("lateral-device-test").hidden = true; };
lateralCheck.src = "assets/newborn-lateral-refined.png";
setGenerationStatus();
