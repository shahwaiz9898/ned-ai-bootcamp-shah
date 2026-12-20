const $ = (s) => document.querySelector(s);
const icon = (name) => icons[name];
const num = (x) => String(x).padStart(2, "0");
const fmt = (n) => (n === null ? "undefined" : String(+n.toFixed(3)));
const vec = (v) => "[" + v.map(fmt).join(", ") + "]";
// Each introduction gives a definition, a reason to use it and an everyday decision.
const lessons = [
  [
    "What is a vector?",
    "A <b>vector</b> is an ordered list of numbers. Rate Action first and Comedy second, each from 0 to 10.",
    "Make both ratings equal. Where does the arrow point? Then switch to 3D and add a third rating.",
    "Keeping the same order lets us compare one person’s Action rating with another’s.",
    "A movie app can look for viewers who share your tastes and suggest films they enjoyed.",
  ],
  [
    "Reading an arrow",
    "An <b>arrow</b> draws a vector as a move from a starting point to an endpoint. The two numbers are called <b>coordinates</b>. They tell you how far to move across and up or down.",
    "Move 4 blocks left and 2 up. Can you reach (−4, 2)?",
    "A distance alone leaves out the direction. Two people can walk four blocks and end up on opposite sides of town.",
    "Imagine a street map with north at the top. To meet a friend, use your café as the starting point and count blocks along each street.",
  ],
  [
    "How long is an arrow?",
    "The <b>magnitude</b> of a vector is the length of its arrow. Here it measures the straight-line distance from a launch point to a delivery address.",
    "Set North to zero. When do the street route and the flight have the same length?",
    "Adding the east and north distances gives the length of a trip along the streets. A straight flight can be shorter.",
    "A delivery planner can use this distance to estimate the shortest possible flight before accounting for obstacles and the return trip.",
  ],
  [
    "Scaling a vector",
    "<b>Scaling</b> means multiplying every number in a vector by the same number. That multiplier is the <b>scale factor</b>.",
    "Try 2, then −1. Which changes the length? Which changes the direction?",
    "To travel twice as far in the same direction, double both steps. Doubling only one can turn the arrow.",
    "A robot moves across a warehouse. Its route for two seconds is twice its one-second move if it keeps the same speed and direction.",
  ],
  [
    "Keeping direction",
    "<b>Normalization</b> keeps an arrow’s direction and changes its length to one. The result is a <b>unit vector</b>.",
    "Normalize the arrow, then drag the original. The new tip stays on the unit circle.",
    "It lets us choose a direction first and set the speed separately. A longer starting arrow no longer makes us move faster.",
    "In a game, pressing Right and Up gives [1, 1]. That diagonal is about 1.41 units long. Normalizing it keeps diagonal movement as fast as moving straight.",
  ],
  [
    "Combine two trips",
    "<b>Vector addition</b> joins two moves into one. Follow arrow A, then start B where A ends. The green arrow connects your starting point to your final position.",
    "Make the second trip undo the first. What is your final position?",
    "It answers “Where did I end up?” even when the path has several turns. Walking out and back cancels the change in position.",
    "A warehouse robot drives to a shelf and then to a packing table. Adding the two moves tells it where the table is relative to the charger it left.",
  ],
  [
    "The dot product",
    "The <b>dot product</b> turns two lists into one number. Multiply each matching pair, then add the results. For arrows, the answer depends on their lengths and how closely they point in the same direction.",
    "Set B to [2, 4], then double it to [4, 8]. Why does the answer change even though B points the same way?",
    "A positive result means the arrows point partly the same way. A negative result means they work against each other. Two nonzero arrows at a square corner (90°) give zero.",
    "Imagine cycling with wind coming from the side. Let A show the wind’s motion and B your travel direction. The sign tells you whether the wind helps, slows you down or blows straight across.",
  ],
  [
    "Cosine similarity",
    "<b>Cosine similarity</b> scores how closely two arrows point in the same direction. It ranges from −1 (opposite) through 0 (a square corner) to 1 (same direction).",
    "Start with arrows pointing the same way. Try 90°, opposite and zero. Can you predict the score each time?",
    "The dot product can grow just because an arrow gets longer. Dividing by both lengths lets us compare patterns even when the totals differ.",
    "A movie app can match someone who watched 3 action films and 4 comedies with someone who watched 6 and 8. Both watched the same mix.",
  ],
  [
    "What counts as close?",
    "<b>Euclidean distance</b> is the straight-line gap between two points. Here each point records how many action films and comedies a viewer watched. A smaller gap means closer counts.",
    "Compare Sara and Ahmed with Ali. Whose counts are closer? Who has the same mix?",
    "Cosine compares proportions. Distance also notices how much each person watched. The best choice depends on the question.",
    "To suggest a film, look for a similar mix of genres. To find viewers with similar numbers of films in each genre, compare the distance between their counts.",
  ],
  [
    "From words to vectors",
    "<b>Text vectorization</b> turns writing into numbers. Follow a job description and a résumé through five steps, then explore two other ways to represent words.",
    "Why does replacing “built APIs” with “developed web services” change the score?",
    "Once the two lists use the same order, we can compare documents using the same cosine calculation we used for movie preferences.",
    "A job seeker can check which terms from a posting appear in a résumé. This is one task in natural language processing (NLP), the field of computing that works with human language.",
  ],
];
let page, a, b, k, normalized, three, mode, yaw, pitch, drag, person;
const purple = "var(--violet)",
  coral = "var(--pink)",
  teal = "var(--teal)";
const answers = [
  "Equal positive values give a diagonal halfway between the axes. Zero and zero give a point with no direction. Each new feature adds one dimension.",
  "The minus sign takes you left. The positive second number takes you up. The order matters, so [2, −4] would land somewhere else.",
  "If either distance is zero, there’s no turn. You travel along one straight line, so both answers agree. With two positive distances, the flight cuts the corner.",
  "A factor of 2 doubles the distance. A factor of −1 reverses the arrow and leaves its length unchanged.",
  "The circle marks every point one unit away from the origin. [3, 4] becomes [0.6, 0.8] because its length was 5.",
  "For [3, 1], take [−3, −1] back. The two trips add to [0, 0]. You walked some distance but ended where you started.",
  "Doubling B doubles both products before you add them. For the starting A, the answer goes from 12 to 24. To compare direction alone, make both arrows one unit long first. The next chapter shows how.",
  "The same direction gives 1, a right angle gives 0 and opposite directions give −1. A zero vector has no direction. There is no score because we would have to divide by zero.",
  "Ahmed is closer by distance (about 1.41). Sara watched twice as many of each genre as Ali, so their cosine is 1. Choose a measure to match the question.",
  "The starter score drops from 75% to 50%. Only Python and SQL still overlap. Word choice changed the score even though the experience described was similar.",
];
const presets = [
  [
    "Movie preferences",
    "Action",
    "Comedy",
    "Horror",
    "clapperboard",
    "swords",
    "laugh",
    "ghost",
  ],
  [
    "Study hours",
    "Python",
    "SQL",
    "Maths",
    "book-open",
    "code-xml",
    "layers-3",
    "box",
  ],
];
const story = $("#story"),
  plot = $("#plot"),
  panel = $("#panel"),
  modal = $("dialog");
document.querySelectorAll("[data-icon]").forEach((el) => {
  el.setAttribute(
    "aria-label",
    el.textContent || el.getAttribute("aria-label"),
  );
  el.insertAdjacentHTML("afterbegin", icon(el.dataset.icon));
});
function openModal(title, html) {
  $("#modalTitle").textContent = title;
  $("#content").innerHTML = html;
  modal.showModal();
}
$("#chapters").onclick = () =>
  openModal(
    "Chapters",
    lessons
      .map(
        ([title], i) =>
          `<button class="chapter ${page === i ? "active" : ""}" onclick="go(${i})"><em>${num(i + 1)}</em> ${title}</button>`,
      )
      .join(""),
  );
$("#theme").onclick = () => {
  const dark = document.body.classList.toggle("dark");
  $("#theme").innerHTML = icon(dark ? "sun" : "moon");
  draw();
  try {
    localStorage.vectorDark = dark ? "yes" : "no";
  } catch {}
};

function go(i) {
  modal.close();
  if (i === 10) i = 0;
  location.hash = "chapter-" + (i + 1);
  load(i);
}
function fromHash() {
  const n = Number(location.hash.split("-")[1]);
  return Number.isInteger(n) && n >= 1 && n <= 10 ? n - 1 : 0;
}
window.onhashchange = () => {
  if (page !== fromHash()) load(fromHash());
  if (location.hash === "#chapter-10-embeddings" && labStep !== 6)
    changeStage(6);
};
function load(i) {
  page = i;
  $("#lesson").classList.remove("semantic");
  $("#hint").hidden = false;
  panel.classList.remove("full");
  mode = 0;
  three = false;
  $("#lesson").classList.toggle("textlesson", i === 9);
  $("#progress").innerHTML =
    `CHAPTER ${num(i + 1)} / 10 <div id="track">${lessons.map(([t], j) => `<button class="${j === i ? "current" : j < i ? "past" : ""}" title="${t}" aria-label="${t}" onclick="go(${j})"></button>`).join("")}</div>`;
  $("#prev").disabled = !i;
  $("#prev").onclick = () => go(i - 1);
  $("#next").innerHTML =
    (i === 9 ? "Start again" : "Next chapter") + icon("arrow-right");
  $("#next").onclick = () => go(i + 1);
  reset();
  window.scrollTo(0, 0);
}
let step3D, comparison, created, labStep, allWords, areaView;
function resetCamera() {
  if (comparison) {
    yaw = Math.PI / 4;
    pitch = -0.34;
    return;
  }
  yaw = -0.57;
  pitch = 0.38;
}
function reset() {
  created = false;
  labStep = 0;
  resetSentences();
  allWords = false;
  areaView = 0;
  a = [
    [7, 4, 6],
    [4, 3],
    [3, 4],
    [3, 2],
    [3, 4],
    [3, 1],
    [4, 1],
    [3, 4],
    [3, 4],
    [],
  ][page];
  b = page === 5 ? [1, 3] : page === 6 ? [2, 4] : [6, 8];
  person = "Sara";
  k = 2;
  normalized = false;
  step3D = 0;
  resetCamera();
  drag = null;
  build();
}
function field(id, label, color, min = -5, max = 5, step = 1, symbol = "") {
  return `<div class="field" style="--color:${color}"><div class="label"><span>${symbol ? icon(symbol) : ""}${label}</span>
    <input id="n${id}" aria-label="${label} value" type="number" min="${min}" max="${max}" step="${step}"></div>
    <input id="r${id}" aria-label="${label}" type="range" min="${min}" max="${max}" step="${step}">
    <div class="bounds"><span>${min}</span><span>${max}</span></div></div>`;
}
const action = (label, cmd) => `<button onclick="${cmd}">${label}</button>`;
function controls() {
  const p = presets[mode];
  if (!page)
    return (
      `<div class="row"><strong>${icon(p[4])} ${mode ? "Your hours" : "Your ratings"}</strong><select aria-label="Example" onchange="mode=+this.value;created=false;build()">${presets.map(([name], i) => `<option value="${i}" ${i === mode ? "selected" : ""}>${name}</option>`).join("")}</select></div>` +
      [purple, coral, teal]
        .slice(0, three ? 3 : 2)
        .map((c, i) =>
          field(
            "a" + i,
            (three ? "xyz"[i] + " · " : "") + p[i + 1],
            c,
            0,
            10,
            1,
            p[i + 5],
          ),
        )
        .join("")
    );
  if (page === 9)
    return `<b>Job description</b><textarea aria-label="Job description" id="jd" rows="3" maxlength="600">We need Python, SQL, Pandas and experience building APIs.</textarea>
    <b>Résumé excerpt</b><textarea aria-label="Résumé excerpt" id="cv" rows="3" maxlength="600">I built APIs with Python, SQL and Docker.</textarea>
    <div class="actions">${action("Try a paraphrase", "$('#cv').value='I developed web services with Python, SQL and Docker.';update()")}${action("Repeat Python", "repeatPython()")}${action("Restore", "restoreTexts()")}</div><small>Use sample text. Everything stays in this browser.</small>`;
  if (page === 8)
    return (
      `<strong>Ali &nbsp; [3, 4]</strong><small>Compare action and comedy counts</small><div class="actions">${action("Sara [6, 8]", "b=[6,8];person='Sara';update()")}${action("Ahmed [4, 3]", "b=[4,3];person='Ahmed';update()")}</div>` +
      field("b0", "Action", coral, 0, 10) +
      field("b1", "Comedy", coral, 0, 10)
    );
  if (page >= 5)
    return (
      ["a", "b"]
        .map(
          (v, i) =>
            `<div class="pair" style="--color:${i ? coral : purple}"><b>Vector ${v.toUpperCase()}</b>${[0, 1].map((j) => `<label>${"xy"[j]} <input type="number" id="n${v + j}" min="-10" max="10" step="1" aria-label="${v.toUpperCase()} ${"xy"[j]}"></label>`).join("")}</div>`,
        )
        .join("") +
      '<div class="actions">' +
      (page === 5
        ? action("Undo trip", "b=times(a,-1);update()")
        : action("Same direction", "a=[2,3];b=[4,6];update()") +
          action("90°", "b=[-a[1],a[0]];update()") +
          action("Opposite", "b=times(a,-1);update()") +
          action("Zero", "b=[0,0];update()")) +
      "</div>"
    );
  return (
    field(
      "a0",
      page === 2 ? "East (km)" : "Horizontal (x)",
      purple,
      page === 2 ? 0 : -5,
      page === 2 ? 10 : 5,
    ) +
    field(
      "a1",
      page === 2 ? "North (km)" : "Vertical (y)",
      coral,
      page === 2 ? 0 : -5,
      page === 2 ? 10 : 5,
    ) +
    (page === 3
      ? field("k", "Scale factor", teal, -2, 2, 0.25)
      : page === 4
        ? '<button class="primary" id="norm" onclick="toggleUnit()"></button>'
        : "")
  );
}
function showStep(step) {
  const wasComparing = !!comparison;
  comparison = null;
  if (wasComparing) resetCamera();
  step3D = step;
  update();
}
function showProfile(first, third) {
  const entering = !comparison;
  comparison = {
    original: [third, 6, first],
    name: first === 9 ? "Sara" : "Ali",
  };
  if (entering) resetCamera();
  a = [first, 6, third];
  step3D = 0;
  update();
}
function key(kind, label, color = "") {
  return `<span><span aria-hidden="true" class="key ${kind}" style="color:${color}"></span>${label}</span>`;
}
function legendRow(main, secondary = "") {
  const html =
    `<div>${main}</div>` + (secondary ? `<div>${secondary}</div>` : "");
  const legend = $("#legend");
  if (legend.innerHTML !== html) legend.innerHTML = html;
}
function legend2D() {
  const pair =
    key("dotA", "Vector A " + vec(a)) + key("dotB", "Vector B " + vec(b));
  const original = key("gray", "Original " + vec(a));
  const tip = key("dotA", "Tip " + vec(a));
  switch (page) {
    case 0:
      return legendRow(
        key("dotA", presets[mode][1] + " " + a[0]) +
          key("dotB", presets[mode][2] + " " + a[1]),
      );
    case 1:
      return legendRow(tip + key("ink", "Start [0, 0]"));
    case 2:
      return legendRow(
        key("dash", "Streets " + (a[0] + a[1]) + " km", teal) +
          key("solid", "Flight " + fmt(lengthOf(a)) + " km", purple),
      );
    case 3:
      return legendRow(original + key("solid", "Scaled " + vec(times(a, k))));
    case 4:
      return legendRow(
        (normalized ? original : tip) +
          key("ring", "Length 1") +
          (normalized && lengthOf(a) ? key("solid", "Unit vector") : ""),
      );
    case 5:
      return legendRow(
        pair,
        key("solid", "Sum " + vec(plus(a, b))) +
          key("dash", "Second trip", coral),
      );
    case 6:
      return legendRow(
        pair,
        !lengthOf(b)
          ? "B has no direction to project onto."
          : key("solid", "Projection of A onto B") +
              key("dash", "Perpendicular from A’s tip"),
      );
    case 7:
      return legendRow(
        pair,
        cosine(a, b) === null
          ? "No angle at zero length"
          : key("angle", "Angle between A and B"),
      );
    case 8:
      return legendRow(
        key("solid", "Ali " + vec(a), purple) +
          key("dotB", person + " " + vec(b)),
        key("dash", "Distance between tips"),
      );
  }
}
// Explain the actual values on screen, including the cases where division is impossible.
function explain() {
  const [x, y] = a,
    [u, v] = b,
    len = lengthOf(a),
    other = lengthOf(b),
    product = dot(a, b);
  const [first, second, third] = presets[mode].slice(1);
  let heading, paragraphs;
  const move = (n, pos, neg) =>
    n ? Math.abs(n) + " " + (n > 0 ? pos : neg) : "0 steps";
  switch (page) {
    case 0:
      heading = "Your first vector";
      if (three) {
        const labels = [first, second, third];
        const route = a.map((n, i) => (i < step3D ? n : 0));
        if (comparison) {
          heading = "Compare two profiles";
          paragraphs = [
            `The dark arrow shows <b>${vec(a)}</b>. The gray arrow shows ${comparison.name}’s <b>${vec(comparison.original)}</b>. Compare one position at a time to see where they differ.`,
            `Change just ${third}. Only the third number changes. Select Profile to return to a single arrow.`,
          ];
        } else if (step3D === 0) {
          heading = "Read the three numbers";
          paragraphs = [
            `Read <b>${vec(a)}</b> in order. The dark arrow starts at [0, 0, 0] and ends at x = ${x}, y = ${y}, z = ${a[2]}. The dotted lines show each step.`,
            `Change only ${third} and watch the tip move along the z direction. Drag the graph to look from another side. The three values stay the same when you turn the view.`,
            "Select 1, 2 and 3 above the graph to trace each move.",
          ];
        } else if (step3D === 4) {
          heading = "What does Combine do?";
          paragraphs = [
            `The colored arrows trace the three moves in order. The dark arrow goes directly from [0, 0, 0] to <b>${vec(a)}</b>. Both routes finish at the same point.`,
            `Adding the numbers gives ${x + a[1] + a[2]}. That total loses the individual values. The combined vector keeps a separate place for each one.`,
          ];
        } else {
          const i = step3D - 1;
          heading = `Step ${step3D} · ${labels[i]}`;
          paragraphs = [
            `Start at ${vec(a.map((n, j) => (j < i ? n : 0)))}. Move ${a[i]} units in the ${"xyz"[i]} direction. The tip is now at <b>${vec(route)}</b>.`,
            i < 2
              ? `We’ve only used the first ${i === 0 ? "number" : "two numbers"} so far. Select ${step3D + 1} to add ${labels[step3D]}.`
              : "You’ve reached the full profile. Select Combine to see a single arrow reach the same point.",
          ];
        }
      } else
        paragraphs = [
          `${created ? "<strong>Congratulations! You’ve created your first vector.</strong> " : ""}In <b>${vec([x, y])}</b>, ${x} belongs to ${first} and ${y} belongs to ${second}.`,
          `Why keep the order? ${x === y ? "Try changing just the first number. Only " + first + " changes." : `Swap them to get <b>${vec([y, x])}</b>. Now ${first} gets ${y} and ${second} gets ${x}. The total is the same, but the profile changes.`}`,
          `The graph draws that same list. Start at zero, move ${x} across and ${y} up. ${x || y ? "The arrow ends at your two numbers." : "Both numbers are zero, so the tip stays at the start."}`,
        ];
      break;
    case 1:
      heading = "Read the two numbers";
      paragraphs = [
        `The crossing of the two lines is the <b>origin</b>, our starting point. The horizontal line is called x and the vertical line is called y.`,
        `Read <b>${vec(a)}</b> as instructions. On x, move ${move(x, "right", "left")}. On y, move ${move(y, "up", "down")}. Each numbered line is an axis. The dotted guides help you read the tip’s position on each axis.`,
      ];
      break;
    case 2:
      heading = "Why two answers?";
      paragraphs = [
        `<b>Along the streets</b> you go ${x} km east, turn, then go ${y} km north. Adding gives ${x} + ${y} = <b>${x + y} km</b>. That’s exactly right for this route.`,
        !x || !y
          ? "<b>No turn this time.</b> The two paths lie on top of each other. Give both directions a positive distance to see the shortcut."
          : `<b>Flying straight</b> cuts across the corner. The arrow measures how far apart the start and finish are. The drone saves ${fmt(x + y - len)} km by skipping the turn.`,
        !x || !y
          ? "The only distance you travel is the nonzero side, if there is one."
          : `<b>Why squares?</b> East and north meet at a square corner (90°). For this kind of triangle, a square drawn on the diagonal has the same area as the two smaller squares together. That rule is the <b>Pythagorean theorem</b>. Select “Why squares?” below the map to see why it works.`,
        `The two areas are ${x} × ${x} = ${x * x} and ${y} × ${y} = ${y * y}. Together that’s <b>${x * x + y * y} square kilometers</b>. We want the side length in kilometers. What number times itself gives ${x * x + y * y}? The square root (√) answers that. ${Number.isInteger(len) ? `${len} × ${len} = ${x * x + y * y}, so the length is <b>${len} km</b>.` : `The length is about <b>${fmt(len)} km</b>.`}`,
      ];
      break;
    case 3:
      heading = "Read the new route";
      paragraphs = [
        `The gray arrow is the original route. Multiply both steps by ${k}. Across, ${x} × ${k} = ${x * k}. Up or down, ${y} × ${k} = ${y * k}. That gives <b>${vec(times(a, k))}</b>.`,
        !len
          ? "There is no movement to scale. Move the gray tip away from the origin."
          : k === 0
            ? "Both steps became zero. The new route ends where it began."
            : `The new length is ${Math.abs(k)} times the old length. ${k < 0 ? "The minus sign reverses the direction." : "A positive multiplier keeps the direction."} ${k === 1 ? "That’s why the arrows overlap exactly." : ""}`,
      ];
      break;
    case 4:
      heading = "Make a one-unit arrow";
      paragraphs = [
        "Imagine sharing a walking direction with a friend who will travel a different distance. A <b>unit vector</b> gives the direction using a standard length of one.",
        len
          ? `Divide both steps by the original length, about ${fmt(len)}. The result is <b>${vec(times(a, 1 / len))}</b>. ${normalized ? "The green tip lies" : "Press Normalize to see the tip land"} on the circle. Every point there is one unit from the center.`
          : "The length is zero. We cannot divide by zero, and there is no direction to keep. Move the tip away from the center first.",
      ];
      break;
    case 5:
      heading = "Where do you finish?";
      paragraphs = [
        `Both arrows start at zero so you can compare them. For the actual walk, move B to the end of A without turning it. Follow the orange dashes for this second leg.`,
        `Combine only steps along the same axis. Across, ${x} + (${u}) = ${x + u}. Vertically, ${y} + (${v}) = ${y + v}. ${x + u === 0 && y + v === 0 ? "You’re back at the start. The sum has zero length." : `The green arrow ends at <b>${vec(plus(a, b))}</b>. It shows where you ended up, even if you took a long detour.`}`,
      ];
      break;
    case 6:
      heading = "Read the green shadow";
      paragraphs = [
        `Imagine B lies on a straight road. Drop a line from A’s tip to the road at a right angle. The green part of the road from the start to that meeting point is A’s <b>projection</b> onto B.`,
        !other
          ? "B has zero length, so there is no road direction to project onto. The dot product is still zero because both entries of B are zero."
          : `The shadow has a <b>signed length</b> of about ${fmt(product / other)}. ${product === 0 ? "It ends at the start." : product > 0 ? "It points along B, so we use a plus sign." : "It points against B, so we use a minus sign."} Multiply that signed length by B’s length (about ${fmt(other)}) to get the dot product.`,
        `You can also calculate it directly. The x pair contributes ${x * u} and the y pair contributes ${y * v}. Together they give <b>${product}</b>. This is one number, whereas adding two arrows gives another arrow.`,
      ];
      break;
    case 7:
      heading = "Why divide by length?";
      paragraphs = [
        "Suppose a friend watches twice as many movies in every genre. The dot product doubles even though the mix stays the same. Cosine cancels that change by dividing by both lengths.",
        len && other
          ? `The dot product is ${product}. Divide by ${fmt(len)} × ${fmt(other)} to get about <b>${fmt(cosine(a, b))}</b>. This gives the same result as making both arrows one unit long before taking their dot product.`
          : "A zero arrow has no direction. We can’t divide by its length, so cosine is undefined. Two nonzero arrows at a right angle give a valid score of zero.",
      ];
      break;
    case 8:
      heading = "Two different questions";
      paragraphs = [
        `For viewing counts, compare the tips. They differ by ${Math.abs(x - u)} action films and ${Math.abs(y - v)} comedies. Use the same triangle rule as the drone flight to get a distance of <b>${fmt(lengthOf(plus(a, times(b, -1))))}</b>.`,
        other
          ? `For taste, compare directions. Action makes up ${fmt((100 * x) / (x + y))}% of Ali’s films and ${fmt((100 * u) / (u + v))}% of the other profile. ${x * v === y * u ? "The proportions match, so cosine is 1." : "The mix differs, so cosine falls below 1."}`
          : "With no movies watched there’s no mix to compare. You can still measure distance.",
      ];
      break;
    case 9:
      heading = "What the score can tell us";
      paragraphs = [
        "This comparison checks whether terms appear. It ignores word order. Try typing “no Python experience”. Python still counts as a match, so always read the sentence.",
        "The percentage describes overlap in the chosen representation. It cannot tell us whether a person is qualified.",
      ];
      break;
  }
  $("#how").textContent = heading;
  $("#stepsText").innerHTML = paragraphs
    .map((text) => `<p>${text}</p>`)
    .join("");
}

function build() {
  comparison = null;
  resetCamera();
  let [title, body, tip, why, example] = lessons[page];
  let answer = answers[page];
  if (!page && mode) {
    tip =
      "Set both subjects to the same number of hours. Then switch to 3D and add maths.";
    body =
      "A <b>vector</b> is an ordered list of numbers. Record your study hours this week, with Python first and SQL second.";
    why =
      "A total tells you how long you studied. A vector also tells you how you split the time.";
    example =
      "Compare this week’s study hours with last week’s to see which subject got more practice.";
  }
  if (three) {
    const [first, second, third] = presets[mode].slice(1);
    title = "What is a 3D vector?";
    body = `A <b>3D vector</b> has three numbers in a fixed order. Each position is one <b>dimension</b>. The three numbered lines, called axes, show ${first} on x, ${second} on y and ${third} on z.`;
    why = `Two people can have identical numbers for ${first} and ${second} but very different numbers for ${third}. The third value keeps that difference visible.`;
    example = mode
      ? "A study planner can show how you divided a week among three subjects."
      : "A movie app can use the third rating to tell a horror fan from someone who avoids scary films.";
    tip = `Select Ali or Sara. The other profile stays light gray. Both total 17${mode ? " hours" : " points"}. Why does the arrow move?`;
    answer = `Ali has 9 for ${first} and 2 for ${third}. Sara has 2 for ${first} and 9 for ${third}. Both have 6 for ${second}. Their totals hide that difference.`;
  }
  story.innerHTML = `<div class="intro"><h1>${title}</h1><p>${body}</p><p class="purpose"><b>Why it helps</b> ${why}</p></div><div class="card">${controls()}<div class="read" aria-live="polite"></div></div>
    <section id="explain"><div class="row"><h2 id="how"></h2><button id="python">${icon("code-xml")} Show code</button></div><div id="stepsText"></div><div class="application"><h3>In real life</h3><p>${example}</p></div></section>
    <div class="note">${icon("lightbulb")}<div><b>Try it</b> &nbsp;${tip}${three ? `<div class="actions"><button onclick="showProfile(9,2)">Ali [9, 6, 2]</button><button onclick="showProfile(2,9)">Sara [2, 6, 9]</button></div>` : ""}<details><summary>Show answer</summary>${answer}</details></div></div>`;
  if (page === 9)
    story.insertAdjacentHTML(
      "beforeend",
      `<section class="semanticGuide"><h1>What is an embedding?</h1><p>A model can turn a sentence into a vector. Sentences about similar ideas can point in similar directions, even when they share no words.</p><p class="purpose"><b>Why it helps</b> Imagine searching support tickets for “refund”. You also want to find “Please return my money.”</p><button onclick="showCode()">${icon("code-xml")} Show code</button><div class="note">${icon("lightbulb")}<div><b>Try it</b> Compare Paraphrase with Negation. Which scores higher? Does that mean the sentences agree?</div></div><p><small>Type your own sentences or start with a preset. The first custom comparison loads the model from the playground files. No account or API key is needed.</small></p></section>`,
    );
  $("#python").onclick = showCode;
  $("#legend").hidden = page === 9;
  $("#lesson").classList.toggle("first", !page && !three);
  document.querySelector("#steps")?.remove();
  $("#areaDemo")?.remove();
  if (page === 2)
    plot.insertAdjacentHTML("afterend", '<div id="areaDemo"></div>');
  if (three) {
    plot.insertAdjacentHTML(
      "beforebegin",
      `<div id="steps">${["Profile", ...presets[mode].slice(1, 4), "Combine"].map((name, i) => `<button style="--color:${[ink, purple, coral, teal, ink][i]}" onclick="showStep(${i})">${i > 0 && i < 4 ? i + " " : ""}${name}</button>`).join("")}</div>`,
    );
  }
  $("#title").textContent =
    page === 9 ? "Text lab" : three ? "3D explorer" : "Live graph";
  $("#tools").innerHTML =
    (!page
      ? `<div class="tabs">${[false, true].map((t) => `<button aria-pressed="${three === t}" class="${three === t ? "active" : ""}" onclick="three=${t};step3D=0;build()">${t ? icon("box") + "3D" : "2D"}</button>`).join("")}</div>`
      : "") +
    `<button onclick="reset()" title="Reset" aria-label="Reset">${icon("rotate-ccw")}</button><button id="expand" onclick="expand()" title="Expand graph" aria-label="Expand graph">${icon(panel.classList.contains("full") ? "minimize-2" : "maximize-2")}</button>`;
  $("#hint").innerHTML =
    icon(three ? "move" : "mouse-pointer-2") +
    (three
      ? 'Drag to rotate <button onclick="resetCamera();draw()">Reset view</button>'
      : page === 9
        ? "Edit either text to update every step"
        : page === 8
          ? "Drag the orange tip to try your own comparison"
          : page >= 5
            ? "Drag either arrow tip to change the vectors"
            : "Drag the arrow tip or adjust the sliders");
  story.querySelectorAll("input,textarea").forEach((input) => {
    input.oninput = () => {
      if (input.tagName === "TEXTAREA") return update();
      if (
        (input.type === "number" && !input.checkValidity()) ||
        input.value === ""
      )
        return;
      const [, v, i] = input.id;
      if (three && step3D > 0 && +i >= step3D) step3D = +i + 1;
      if (v === "k") k = +input.value;
      else (v === "a" ? a : b)[i] = +input.value;
      if (page === 8) person = "Custom";
      update(input);
    };
    // Only an invalid numeric entry needs restoring when focus leaves.
    if (input.type === "number")
      input.onblur = () => {
        if (input.value === "" || !input.validity.valid) {
          const [, v, i] = input.id;
          input.value = v === "k" ? k : (v === "a" ? a : b)[i];
        }
      };
  });
  update();
}
let unitProgress = 1,
  frame;
function toggleUnit() {
  normalized = !normalized;
  cancelAnimationFrame(frame);
  unitProgress = 1;
  if (normalized && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const start = performance.now();
    unitProgress = 0;
    function shrink(now) {
      unitProgress = 1 - Math.pow(1 - clamp((now - start) / 550, 0, 1), 3);
      draw();
      if (unitProgress < 1) frame = requestAnimationFrame(shrink);
    }
    frame = requestAnimationFrame(shrink);
  }
  update();
}
function expand() {
  const full = panel.classList.toggle("full");
  $("#expand").innerHTML = icon(full ? "minimize-2" : "maximize-2");
  $("#expand").setAttribute(
    "aria-label",
    full ? "Exit expanded view" : "Expand graph",
  );
}
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && panel.classList.contains("full")) expand();
});
function result(big, detail = "") {
  return `<div class="result">${big}</div><small>${detail}</small>`;
}
function update(active) {
  story.querySelectorAll("input").forEach((el) => {
    const [, v, i] = el.id;
    const value = v === "k" ? k : (v === "a" ? a : b)[i];
    if (el !== active) el.value = value;
    el.style.setProperty(
      "--pct",
      (100 * (value - el.min)) / (el.max - el.min) + "%",
    );
  });
  if (page === 9) {
    docs();
    explain();
    return;
  }
  if (!page && !three && (active || drag)) created = true;
  explain();
  const L = lengthOf(a),
    cos = cosine(a, b);
  if (page === 4) {
    $("#norm").textContent = normalized ? "Show original" : "Normalize";
    $("#norm").disabled = !L;
  }
  const current = a.slice(0, three ? 3 : 2);
  const read = [
    `<div class="row">Your vector <code>[ ${current.map((x, i) => `<span style="color:${[purple, coral, teal][i]}">${x}</span>`).join(", ")} ]</code></div>`,
    result(
      vec(a),
      a[0] === -4 && a[1] === 2
        ? "You reached the destination!"
        : "Horizontal first, vertical second.",
    ),
    result(
      "Streets " + (a[0] + a[1]) + " km · Flight " + fmt(L) + " km",
      "Street route = " +
        a[0] +
        " + " +
        a[1] +
        " km. Direct flight = √(" +
        a[0] +
        "² + " +
        a[1] +
        "²) km.",
    ),
    result(
      vec(a) + " × " + k + " = " + vec(times(a, k)),
      "New length " + fmt(L * Math.abs(k)) + " · Gray shows the original",
    ),
    !L
      ? result("No direction", "A zero vector cannot be normalized.")
      : normalized
        ? result(
            vec(times(a, 1 / L)),
            "Length 1 · Green shows the unit vector.",
          )
        : result(
            "Length " + fmt(L),
            "Divide both numbers by " + fmt(L) + " to get length 1.",
          ),
    result(
      "A + B = " + vec(plus(a, b)),
      "Dashed orange shows B moved to the tip of A.",
    ),
    result(
      `(${a[0]} × ${b[0]}) + (${a[1]} × ${b[1]}) = ${dot(a, b)}`,
      cos === null
        ? "A zero vector has no direction."
        : dot(a, b) === 0
          ? "A is perpendicular to B. Its projection has zero length."
          : "The green segment is A’s projection onto B. It points " +
            (dot(a, b) > 0 ? "along B." : "opposite B.") +
            " Its length is " +
            fmt(Math.abs(dot(a, b)) / lengthOf(b)) +
            ".",
    ),
    cos === null
      ? result("Undefined", "A zero length would mean dividing by zero.")
      : result(
          "Cosine = " + fmt(cos),
          `${dot(a, b)} ÷ (${fmt(L)} × ${fmt(lengthOf(b))}) · Angle ${fmt((Math.acos(cos) * 180) / Math.PI)}°`,
        ),
    result(
      person + " " + vec(b),
      `Distance ${fmt(lengthOf(plus(a, times(b, -1))))} · Cosine ${fmt(cos)}`,
    ),
  ];
  $(".read").innerHTML = read[page];
  if (!three) legend2D();
  if (page === 2) drawAreas();
  if (three) {
    $(".read").innerHTML += `<small>${presets[mode]
      .slice(1, 4)
      .map((label, i) => label + " " + a[i])
      .join(
        " · ",
      )}<br>Total ${a.reduce((sum, n) => sum + n, 0)} ${mode ? "hours" : "points"}</small>`;
  }
  draw();
}
// Draw in CSS pixels so the graph stays crisp at projector and phone sizes.
let W, H, origin, unit, shapes, handles, low, high;
const clamp = (n, min, max) => Math.max(min, Math.min(max, n));
const axis = "var(--axis)",
  ink = "var(--ink)",
  muted = "var(--sub)",
  grid = "var(--grid)";
const point = ([x, y]) => [origin[0] + x * unit, origin[1] - y * unit];
function line([x, y], [u, v], color, width = 1, dash = "") {
  shapes += `<line x1="${x}" y1="${y}" x2="${u}" y2="${v}" stroke="${color}" stroke-width="${width}" stroke-dasharray="${dash}" stroke-linecap="round"/>`;
}
function textAt(
  [x, y],
  str,
  color = muted,
  size = 13,
  weight = 550,
  anchor = "middle",
) {
  shapes += `<text x="${x}" y="${y}" fill="${color}" font-size="${size}" font-weight="${weight}" text-anchor="${anchor}" dy=".35em">${str}</text>`;
}
function circle([x, y], r, color, fill = "var(--paper)", w = 2) {
  shapes += `<circle cx="${x}" cy="${y}" r="${r}" stroke="${color}" fill="${fill}" stroke-width="${w}"/>`;
}
function arrow(start, end, color, id = "") {
  const [x, y] = end,
    dx = x - start[0],
    dy = y - start[1],
    len = Math.hypot(dx, dy);
  const angle = (Math.atan2(dy, dx) * 180) / Math.PI;
  if (len > 1) {
    line(start, end, color, id ? 4 : 3);
    if (len > 23)
      shapes += `<path transform="translate(${x} ${y}) rotate(${angle})" d="M-20 -8 L-3 0 L-20 8 L-16 0Z" fill="${color}"/>`;
  }
  if (id) {
    handles[id] = end;
    circle(end, 14, "none", color, 0);
    shapes = shapes.replace(/\/>$/, ' opacity=".13"/>');
    circle(end, 8, color, "var(--paper)", 3);
    circle(end, 3, color, color, 0);
  }
}
function draw() {
  if (page == null || page === 9) return;
  W = plot.clientWidth;
  H = plot.clientHeight;
  if (!W || !H) return;
  shapes = "";
  handles = {};
  if (three) draw3D();
  else {
    plot.removeAttribute("aria-description");
    draw2D();
  }
  plot.innerHTML = `<svg role="img" aria-label="${$("#title").textContent}, vector ${vec(a.slice(0, three ? 3 : 2))}" style="cursor:${drag ? "grabbing" : three ? "grab" : "crosshair"}">${shapes}</svg>`;
}
function draw2D() {
  const positive = [0, 2, 8].includes(page);
  low = positive ? 0 : page < 5 ? -5 : -10;
  high = positive ? 10 : -low;
  let bound =
    page === 3
      ? 10
      : page === 5
        ? Math.max(10, ...plus(a, b).map(Math.abs))
        : high;
  if (drag) bound = drag.bound;
  const span = positive ? bound : bound * 2;
  unit = Math.min((W - 82) / span, (H - 82) / span);
  origin = positive
    ? [(W - unit * bound) / 2, (H + unit * bound) / 2]
    : [W / 2, H / 2];
  const [ox, oy] = origin;
  const step = unit < 17 ? 5 : unit < 32 ? 2 : 1;
  for (let x = ox % unit; x < W; x += unit) line([x, 0], [x, H], grid);
  for (let y = oy % unit; y < H; y += unit) line([0, y], [W, y], grid);
  line([0, oy], [W - 12, oy], axis, 1.5);
  line([ox, H], [ox, 12], axis, 1.5);
  for (let sign of [-1, 1]) {
    line([W - 18, oy + sign * 4], [W - 12, oy], axis, 1.5);
    line([ox + sign * 4, 18], [ox, 12], axis, 1.5);
  }
  for (let i = positive ? 0 : -bound; i <= bound; i++) {
    if (i % step || !i) continue;
    textAt([ox + i * unit, oy + 19], i, muted, 12);
    textAt([ox - 17, oy - i * unit], i, muted, 12);
  }
  textAt([ox - 15, oy + 18], 0, muted, 12);
  const labels =
    page === 0
      ? presets[mode].slice(1, 3)
      : page === 8
        ? ["Action", "Comedy"]
        : page === 2
          ? ["East", "North"]
          : ["x", "y"];
  textAt([W - 13, oy - 19], labels[0], purple, 14, 750, "end");
  textAt([ox + 14, 19], labels[1], coral, 14, 750, "start");
  const A = point(a),
    B = point(b);
  if (page <= 2) {
    const X = point([a[0], 0]),
      Y = point([0, a[1]]);
    shapes += `<polygon points="${origin} ${X} ${A}" fill="${purple}" opacity=".055"/>`;
    if (page === 2) {
      if (a[0] && a[1]) {
        line(origin, X, teal, 4, "7 6");
        line(X, A, teal, 4, "7 6");
        const n = Math.min(13, unit / 2);
        line([X[0] - n, X[1]], [X[0] - n, X[1] - n], teal, 2);
        line([X[0] - n, X[1] - n], [X[0], X[1] - n], teal, 2);
        circle(X, 4, teal, teal);
      }
    } else {
      line(A, X, purple, 1.8, "5 6");
      line(A, Y, coral, 1.8, "5 6");
      if (a[0]) circle(X, 4, purple, purple);
      if (a[1]) circle(Y, 4, coral, coral);
    }
  }
  if (page === 4) circle(origin, unit, teal, "none", 1.5);
  if (page === 5) {
    const end = point(plus(a, b));
    line(A, end, coral, 2.5, "6 5");
    arrow(origin, end, teal);
  }
  if (page === 6 && lengthOf(b)) {
    const foot = point(times(b, dot(a, b) / dot(b, b)));
    line(A, foot, teal, 2, "4 5");
    if (dot(a, b)) line(origin, foot, teal, 10);
  }
  if (page === 7 && lengthOf(a) && lengthOf(b)) {
    const start = Math.atan2(-a[1], a[0]),
      end = Math.atan2(-b[1], b[0]);
    const diff = Math.atan2(Math.sin(end - start), Math.cos(end - start));
    const r = Math.min(45, unit * Math.min(lengthOf(a), lengthOf(b)) * 0.65);
    const polar = (t) => [ox + Math.cos(t) * r, oy + Math.sin(t) * r];
    shapes += `<path d="M${origin} L${polar(start)} A${r} ${r} 0 0 ${diff > 0 ? 1 : 0} ${polar(end)} Z" fill="${teal}" opacity=".25"/>`;
  }
  if (page === 8) line(A, B, teal, 2.5, "5 5");
  circle(origin, 5, ink, ink);

  if (page >= 5) arrow(origin, B, coral, "b");
  arrow(
    origin,
    A,
    page === 3 || (page === 4 && normalized) ? "var(--original)" : purple,
    page === 8 ? "" : "a",
  );
  if (page === 3) arrow(origin, point(times(a, k)), teal);
  if (page === 4 && normalized && lengthOf(a))
    arrow(
      origin,
      point(times(a, 1 - unitProgress + unitProgress / lengthOf(a))),
      teal,
    );
}
function draw3D() {
  // Project world coordinates with Three.js, then reuse the accessible SVG labels.
  const size = 10,
    scale = Math.min(W, H) / 20;
  const camera = new THREE.OrthographicCamera(
    -W / 2 / scale,
    W / 2 / scale,
    H / 2 / scale,
    -H / 2 / scale,
    0.1,
    200,
  );
  const center = new THREE.Vector3(5, 5, 5);
  camera.position
    .set(
      Math.sin(yaw) * Math.cos(pitch),
      Math.sin(pitch),
      Math.cos(yaw) * Math.cos(pitch),
    )
    .multiplyScalar(50)
    .add(center);
  camera.lookAt(center);
  camera.updateMatrixWorld();
  function project(v) {
    const p = new THREE.Vector3(...v).project(camera);
    return [((1 + p.x) * W) / 2, ((1 - p.y) * H) / 2];
  }
  for (let i = 0; i <= size; i++) {
    line(project([0, 0, i]), project([size, 0, i]), grid);
    line(project([i, 0, 0]), project([i, 0, size]), grid);
    line(project([0, i, 0]), project([size, i, 0]), grid);
    line(project([i, 0, 0]), project([i, size, 0]), grid);
  }
  // Draw a ruler along each projected world axis. Keep the labels upright while rotating.
  const zero = project([0, 0, 0]);
  const placed = [];
  function axisNumber(pos, label, color, size) {
    const [x, y] = pos;
    if (
      x < 10 ||
      y < 10 ||
      x > W - 10 ||
      y > H - 10 ||
      placed.some(([u, v]) => Math.abs(u - x) < 18 && Math.abs(v - y) < 15)
    )
      return;
    placed.push(pos);
    shapes +=
      '<g style="paint-order:stroke;stroke:var(--canvas);stroke-width:3px;stroke-linejoin:round">';
    textAt(pos, label, color, size, 700);
    shapes += "</g>";
  }
  axisNumber([zero[0] - 12, zero[1] + 9], 0, muted, 12);
  for (const [idx, color] of [purple, coral, teal].entries()) {
    const coord = (n) => project([0, 1, 2].map((j) => (j === idx ? n : 0)));
    const end = coord(10);
    const dx = end[0] - zero[0],
      dy = end[1] - zero[1],
      d = Math.hypot(dx, dy);
    if (d < 18) continue;
    const side = idx === 1 ? -1 : 1;
    const mark = (n, r) => {
      const [x, y] = coord(n);
      return [x - (side * r * dy) / d, y + (side * r * dx) / d];
    };
    line(zero, end, color, 1.3);
    axisNumber(coord(10 + (19 / d) * 10), "xyz"[idx], color, 15);
    for (let n = 1; n <= 10; n++) {
      line(mark(n, 0), mark(n, 5), color, 1.3);
      if (n % (d >= 114 ? 2 : 5) === 0) axisNumber(mark(n, 15), n, color, 12);
    }
  }

  if ($("#steps")) {
    $("#title").textContent = comparison
      ? "Compare profiles"
      : [
          "3D explorer",
          "Step 1 · x",
          "Step 2 · y",
          "Step 3 · z",
          "Combined vector",
        ][step3D];
    document.querySelectorAll(".note .actions button").forEach((btn, i) => {
      btn.setAttribute(
        "aria-pressed",
        !!comparison &&
          a[0] === (i ? 2 : 9) &&
          a[1] === 6 &&
          a[2] === (i ? 9 : 2),
      );
    });
  }
  document.querySelectorAll("#steps button").forEach((btn, i) => {
    btn.setAttribute("aria-pressed", !comparison && step3D === i);
  });
  // Walk the three components in order. Each segment has exactly one changing coordinate.
  const points = [[0, 0, 0], [a[0], 0, 0], [a[0], a[1], 0], a].map(project);
  const count = step3D === 0 ? 3 : Math.min(step3D, 3);
  $("#plot").setAttribute(
    "aria-description",
    a
      .slice(0, count)
      .map((n, i) => presets[mode][i + 1] + " " + n)
      .join(", "),
  );
  if (comparison) {
    const { original, name } = comparison;
    const active =
      a[0] === 9 && a[1] === 6 && a[2] === 2
        ? "Ali"
        : a[0] === 2 && a[1] === 6 && a[2] === 9
          ? "Sara"
          : "You";
    const start = points[0],
      end = points[3],
      previous = project(original);
    const same = original.every((v, i) => v === a[i]);
    const faded = "var(--original)";
    arrow(start, previous, faded);
    circle(previous, 5, faded);
    arrow(start, end, ink);
    circle(start, 5, ink);
    circle(end, 5, ink, ink);
    const before = name + " " + vec(original),
      current = active + " " + vec(a);
    legendRow(
      key("gray", before) + key("ink", current),
      same
        ? "Both arrows end at the same point."
        : a.map((n, i) => "xyz"[i] + " = " + n).join(" · "),
    );
    plot.setAttribute("aria-description", before + " compared with " + current);
    return;
  }
  const colors = [purple, coral, teal];
  if (step3D === 0) {
    for (let i = 0; i < 3; i++)
      line(points[i], points[i + 1], colors[i], 2, "4 5");
    arrow(points[0], points[3], ink);
    circle(points[0], 5, ink);
    circle(points[3], 5, ink, ink);
    legendRow(
      a
        .map((value, i) =>
          key(
            "dash",
            "xyz"[i] + " = " + value + " · " + presets[mode][i + 1],
            colors[i],
          ),
        )
        .join(""),
      key("ink", "Profile " + vec(a)),
    );
    return;
  }
  const keys = [];
  function segment(start, end, color, label) {
    const dx = end[0] - start[0],
      dy = end[1] - start[1],
      len = Math.hypot(dx, dy);
    const angle = (Math.atan2(dy, dx) * 180) / Math.PI;
    const head = Math.min(16, len * 0.48);
    if (len > 1) {
      shapes += `<g transform="translate(${start}) rotate(${angle})" fill="${color}">
        <rect y="-2.4" width="${len - head * 0.75}" height="4.8" rx="2"/>
        <path d="M${len} 0 l-${head} -${head * 0.47} v${head * 0.94} Z"/></g>`;
    }
    keys.push(key("solid", label, color));
  }
  if (step3D === 4 && a.filter(Boolean).length > 1)
    segment(points[0], points[3], ink, "Combined " + vec(a));
  for (let i = 0; i < count; i++) {
    segment(
      points[i],
      points[i + 1],
      i < count - 1 && step3D < 4 ? "var(--original)" : colors[i],
      "xyz"[i] + " = " + a[i] + " · " + presets[mode][i + 1],
    );
  }
  circle(points[0], 5, ink);
  circle(points[count], 5, ink, ink);
  if (keys.length > count) keys.push(keys.shift());
  if (step3D < 4) {
    for (let i = count; i < 3; i++)
      keys.push(
        key(
          "solid",
          "xyz"[i] + " = 0 · " + presets[mode][i + 1],
          "var(--original)",
        ),
      );
    legendRow(
      keys.join(""),
      "Step " + step3D + "   " + vec(a.map((n, i) => (i < count ? n : 0))),
    );
    return;
  }
  legendRow(keys.slice(0, count).join(""), keys[count] || "Combined " + vec(a));
}
plot.onpointerdown = (e) => {
  if (page === 9 || drag) return;
  const rect = plot.getBoundingClientRect(),
    x = e.clientX - rect.left,
    y = e.clientY - rect.top;
  const dist = (h) => Math.hypot(h[0] - x, h[1] - y);
  const id = Object.keys(handles).sort(
    (u, v) => dist(handles[u]) - dist(handles[v]),
  )[0];
  if (!three && dist(handles[id]) > 32 && Object.keys(handles).length > 1)
    return;
  drag = {
    id,
    x: e.clientX,
    y: e.clientY,
    yaw,
    pitch,
    bound: Math.round(Math.min(W - 82, H - 82) / unit / (low === 0 ? 1 : 2)),
  };
  plot.setPointerCapture(e.pointerId);
  if (!three && dist(handles[id]) > 16) plot.onpointermove(e);
};
plot.onpointermove = (e) => {
  if (!drag) return;
  if (three) {
    yaw = drag.yaw + (e.clientX - drag.x) * 0.012;
    pitch = clamp(drag.pitch + (e.clientY - drag.y) * 0.009, -1.4, 1.4);
  } else {
    const rect = plot.getBoundingClientRect();
    const v = drag.id === "a" ? a : b;
    v[0] = clamp(
      Math.round((e.clientX - rect.left - origin[0]) / unit),
      low,
      high,
    );
    v[1] = clamp(
      Math.round((origin[1] - e.clientY + rect.top) / unit),
      low,
      high,
    );
    if (page === 8) person = "Custom";
  }
  update();
};
plot.onlostpointercapture = () => {
  drag = null;
  draw();
};
new ResizeObserver(draw).observe(plot);
function showCode() {
  if (page === 9 && labStep === 6) {
    openModal(
      "Compare two sentence representations",
      '<p>Use the Python setup in the playground README. Edit the two sentences to try your own example.</p><pre></pre><button class="primary" id="copy">' +
        icon("copy") +
        "Copy code</button>",
    );
    return fillCode(embeddingCode());
  }
  const A = vec(a.slice(0, three ? a.length : 2));
  const snippets = [
    [
      "Create a vector from your numbers",
      "Keep the values in the same order as the sliders. NumPy stores them together in an array.",
      three && step3D > 0 && step3D < 4
        ? `# Leave the moves we haven’t taken yet at zero.
step = a.copy()
step[${step3D}:] = 0
print("Current position", step)`
        : `# Read the entries in order: ${presets[mode].slice(1, three ? 4 : 3).join(", ")}
print("Your vector", a)`,
    ],
    [
      "Read the coordinates",
      "Python counts positions from zero. Position 0 gives the horizontal move and position 1 gives the vertical move.",
      `# Read each move separately. Negative means left or down.
print("Horizontal", a[0])
print("Vertical", a[1])`,
    ],
    [
      "Calculate the street and flight distances",
      "Add the two street lengths for the trip around the corner. To measure the straight flight, square both distances, add the squares and take the square root.",
      `# Each entry is a distance in kilometers.
east, north = a

# The street route travels both sides in full.
print("Streets (km)", east + north)

# **2 means multiply a number by itself.
area = east**2 + north**2
print("Squared distance (km²)", area)

# sqrt finds the side length of a square with this area.
flight = np.sqrt(area)
print("Direct flight (km)", flight)

# NumPy can do the same calculation in one step.
print("Vector length (km)", np.linalg.norm(a))`,
    ],
    [
      "Scale every step",
      "One multiplier acts on both coordinates. Compare the new vector with the original.",
      `# Negative factors also reverse the direction.
factor = ${k}
print("Original", a)
print("Scaled", a * factor)`,
    ],
    [
      "Find the unit vector",
      "Divide every coordinate by the original length. The result points the same way and has length 1.",
      `# Measure before dividing. Zero has no direction.
length = np.linalg.norm(a)
if length == 0:
    print("Cannot normalize a zero vector")
else:
    unit = a / length  # divide each entry by the same length
    print("Unit vector", unit)
    print("Check its length", np.linalg.norm(unit))`,
    ],
    [
      "Find the end of the second trip",
      "Add the two horizontal moves and the two vertical moves. NumPy pairs the entries by their position.",
      `# Start at zero, take trip A, then trip B.
destination = a + b
print("Final position", destination)`,
    ],
    [
      "Calculate the dot product",
      "Multiply the two horizontal entries, then the vertical ones. Adding both products gives one number.",
      `# Show the matching products before adding them.
print("Products", a * b)
print("Sum of products", (a * b).sum())
print("Dot product", np.dot(a, b))  # same answer`,
    ],
    [
      "Compare the directions",
      "Divide the dot product by both vector lengths. Check for zero first because division by zero is undefined.",
      "",
    ],
    [
      "Compare viewing counts and genre mix",
      "The length of the difference vector gives the gap between tips. Cosine compares the directions of the original vectors.",
      `# Subtract matching counts before measuring the gap.
print("Distance", np.linalg.norm(a - b))
`,
    ],
    [
      "Turn two texts into vectors",
      "Enter each document on one line. The vocabulary matches the selected mode. Compare the presence score with the TF-IDF score.",
      "",
    ],
  ];
  let [title, description, steps] = snippets[page];
  if (page === 7 || page === 8)
    steps += `# Find both lengths and multiply them.
size = np.linalg.norm(a) * np.linalg.norm(b)
if size == 0:
    print("Cosine is undefined")
else:
    # Remove the effect of length from the dot product.
    print("Cosine", np.dot(a, b) / size)`;
  let code =
    page === 9
      ? textCode()
      : `import numpy as np  # np is a short name for NumPy

# Start with the numbers from the graph.
a = np.array(${A})
${page >= 5 ? "b = np.array(" + vec(b) + ")\n" : ""}
${steps}`;
  const note = code.includes("np.linalg.norm")
    ? `<div class="normNote"><b>What does np.linalg.norm(a) mean?</b><p><code>np</code> is our short name for NumPy. <code>linalg</code> stands for <b>linear algebra</b>, the part of math that deals with vectors and matrices.</p><p><code>norm(a)</code> is a function that returns one number. For the vectors here, its default is the straight-line length. It squares each entry, adds the squares and takes the square root.</p><p>${page === 9 ? "For [1, 1, 0], the length is √(1 + 1 + 0) ≈ 1.414." : `For ${A}, √(${a.map((n) => "(" + n + ")²").join(" + ")}) ≈ ${fmt(lengthOf(a))}.`} The original vector stays unchanged.</p></div>`
    : "";
  openModal(
    title,
    "<p>" +
      description +
      "</p>" +
      note +
      '<pre></pre><button class="primary" id="copy">' +
      icon("copy") +
      "Copy code</button>",
  );
}
function fillCode(code) {
  $("pre").textContent = code;
  $("#copy").onclick = async () => {
    try {
      await navigator.clipboard.writeText(code);
      $("#copy").textContent = "Copied";
    } catch {
      window.getSelection().selectAllChildren($("pre"));
      $("#copy").textContent = "Selected · use Ctrl/Cmd + C";
    }
  };
}
load(fromHash());
if (location.hash === "#chapter-10-embeddings") changeStage(6);

try {
  if (localStorage.vectorDark === "yes") $("#theme").click();
} catch {}
