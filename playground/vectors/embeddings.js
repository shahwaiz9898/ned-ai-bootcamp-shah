// Both visualizations use the true cosine of the selected high-dimensional pair.

const examples = [
  [
    "Paraphrase",
    0,
    1,
    "A child and a kid can mean the same thing. Sleeping and taking a nap describe similar actions. No word matches, yet the embedding arrows point in similar directions.",
  ],
  [
    "Different topics",
    0,
    3,
    "Both sentences start with “The”. That gives TF-IDF a small overlap, even though a nap and a flight delay have little to do with each other.",
  ],
  [
    "Negation",
    0,
    2,
    "Adding “not” reverses the claim. Both scores can stay high because the topic and most of the words are the same. A high cosine cannot verify a fact.",
  ],
  [
    "Refund request",
    5,
    6,
    "A support search for “refund” could miss a customer asking for their money back. An embedding can connect these requests despite the different words.",
  ],
  [
    "Swapped roles",
    8,
    9,
    "The same words in a different order give TF-IDF a perfect match. The model also gives a high score here, even though the money changes hands in the opposite direction.",
  ],
  [
    "Résumé",
    10,
    11,
    "The two descriptions share tools. The model gives the two descriptions a high similarity score despite the change in wording. Neither score tells you how well someone did the work.",
  ],
];
let drafts = sentences.slice(0, 2).map((s) => s.text);
let renderedPair,
  inputTimer,
  requestVersion = 0,
  savedCoordinate = 1;
const encoded = new Map(sentences.map((s) => [s.text, s]));
function resetSentences() {
  clearTimeout(inputTimer);
  requestVersion++;
  drafts = sentences.slice(0, 2).map((s) => s.text);
  savedCoordinate = 1;
  renderedPair = null;
  for (const text of [...encoded.keys()].slice(sentences.length))
    encoded.delete(text);
}
function choosePair(i, j) {
  drafts = [sentences[i].text, sentences[j].text];
  initSentenceFields();
}
function initSentenceFields() {
  document
    .querySelectorAll(".sentenceChoice textarea")
    .forEach((field, i) => (field.value = drafts[i]));
  refreshComparison();
}
function editSentence(i, value) {
  drafts[i] = value;
  refreshComparison();
}
function embeddingLesson() {
  return `<h2>Same idea, different words?</h2>
 <p>Type two short English sentences or choose an example. Try replacing a word with a synonym.</p>
 <div class="actions pairPresets">${examples.map(([name, i, j]) => `<button onclick="choosePair(${i},${j})">${name}</button>`).join("")}</div>
 <div class="typingPair">${["A", "B"]
   .map(
     (name, i) => `<div class="sentenceChoice">
 <div class="row"><label for="sentence${name}"><b>Sentence ${name}</b></label>
 <select aria-label="Pick an example for ${name}" onchange="drafts[${i}]=sentences[+this.value].text;initSentenceFields()">
 <option value="" disabled>Examples</option>${sentences.map((s, j) => `<option value="${j}">${s.text}</option>`).join("")}</select></div>
 <textarea id="sentence${name}" placeholder="Type sentence ${name}…" rows="2" maxlength="400" oninput="editSentence(${i},this.value)"></textarea></div>`,
   )
   .join("")}
 </div><small id="modelStatus" role="status"></small>
 <div id="liveComparison"></div>`;
}
function refreshComparison() {
  // Keep the inputs mounted and discard any late result for an older edit.
  const version = ++requestVersion;
  clearTimeout(inputTimer);
  const output = $("#liveComparison"),
    status = $("#modelStatus");
  const texts = drafts.map((t) => t.trim());
  const matches = texts.map((t) => sentences.findIndex((s) => s.text === t));
  document.querySelectorAll(".pairPresets button").forEach((button, n) => {
    button.setAttribute(
      "aria-pressed",
      examples[n][1] === matches[0] && examples[n][2] === matches[1],
    );
  });
  document
    .querySelectorAll(".sentenceChoice select")
    .forEach((select) => (select.value = ""));
  renderedPair = null;
  if (texts.some((t) => !tokenize(t).length)) {
    status.textContent =
      "Enter a word or number in both fields to compare them.";
    output.replaceChildren();
    return;
  }
  const model = analyzeText(...texts, true);
  const display = (pair) => {
    if (version !== requestVersion || !output.isConnected) return;
    renderedPair = pair;
    status.textContent = pair.some((s) => s.truncated)
      ? "MiniLM used the first 126 tokens of a long sentence. TF-IDF used the full text."
      : "Compared on this device · Your sentences stay in this tab.";
    output.innerHTML = renderScores(pair, model, matches);
    $("#coordinate").value = savedCoordinate;
    inspectCoordinate();
  };
  const cached = texts.map((t) => encoded.get(t));
  if (cached.every(Boolean)) return display(cached);
  status.textContent = modelPromise
    ? "Updating the embedding…"
    : "Loading MiniLM locally for the first time…";
  output.innerHTML = `<div class="angleGrid">${scoreDiagram("TF-IDF", cosine(...model.weighted))}<div class="angleCard"><b>Embedding</b><div class="cosValue">…</div><small>Calculating</small></div></div>`;
  inputTimer = setTimeout(async () => {
    if (!output.isConnected) return;
    try {
      const encode = await loadMiniModel();
      const pair = [];
      for (const text of texts) {
        if (version !== requestVersion || !output.isConnected) return;
        const item = encoded.get(text) || (await encode(text));
        if (version !== requestVersion || !output.isConnected) return;
        if (encoded.size >= sentences.length + 20 && !encoded.has(text))
          encoded.delete([...encoded.keys()][sentences.length]);
        encoded.set(text, item);
        pair.push(item);
      }
      display(pair);
    } catch (error) {
      if (version !== requestVersion || !output.isConnected) return;
      status.textContent =
        "MiniLM couldn’t load. Check that vendor/minilm is present and use a current browser. Saved examples still work.";
      output.querySelector(".angleCard:last-child").innerHTML =
        '<b>Embedding unavailable</b><button onclick="refreshComparison()">Retry</button>';
      console.error(error);
    }
  }, 220);
}
function scoreDiagram(name, score) {
  const theta = Math.acos(score),
    degrees = (theta * 180) / Math.PI;
  const x = 108,
    y = 110;
  const pt = (r) => [x + r * Math.cos(theta), y - r * Math.sin(theta)];

  return `<div class="angleCard"><b>${name}</b><div class="cosValue">${score.toFixed(3)}</div>
 <svg viewBox="0 0 216 130" role="img" aria-label="${name} cosine ${score.toFixed(3)}, angle ${degrees.toFixed(1)} degrees">
 <path d="M22 110 A86 86 0 0 1 194 110" fill="none" stroke="var(--border)" stroke-width="2" stroke-dasharray="4 4"/>
 <path d="M108 110 L144 110 A36 36 0 0 0 ${pt(36)} Z" fill="var(--teal)" opacity=".16"/>
 <path d="M108 110H194" stroke="var(--violet)" stroke-width="5"/>
 <path d="M194 110l-14 -7v14Z" fill="var(--violet)"/>
 <g transform="rotate(${-degrees} 108 110)" fill="var(--pink)"><path d="M108 110H187" stroke="var(--pink)" stroke-width="3"/><path d="M194 110l-13 -5v10Z"/></g>
 <circle cx="108" cy="110" r="5" fill="var(--ink)"/></svg><small>${degrees.toFixed(1)}° apart</small></div>`;
}
function inspectCoordinate() {
  const i = Number($("#coordinate").value) - 1;
  savedCoordinate = i + 1;
  const [left, right] = renderedPair.map((s) => s.vector[i]);
  document.querySelectorAll(".heat").forEach((strip) => {
    strip.querySelector(".selectedValue")?.classList.remove("selectedValue");
    strip.children[i].classList.add("selectedValue");
  });
  $("#coordinateValue").textContent = `Position ${i + 1} of 384`;
  $("#productValue").textContent =
    `${left.toFixed(4)} × ${right.toFixed(4)} ≈ ${(left * right).toFixed(5)}`;
}
function renderScores(pair, model, [x, y]) {
  const [left, right] = pair;
  const match = model.terms.filter(
    (t, i) => model.vectors[0][i] && model.vectors[1][i],
  );
  const tf = cosine(...model.weighted);
  const sem = cosine(left.vector, right.vector);
  const preset = examples.find(([, i, j]) => x === i && y === j);
  const takeaway =
    left.text === right.text
      ? "The sentences are identical. Both pairs of arrows overlap and their cosine is 1."
      : preset?.[3] ||
        "Compare the shared words with the overall topic. Would these two sentences answer the same question? Read them before deciding.";
  const tokens = pair
    .map(
      (s, i) =>
        `<div class="tokenLine"><b>${i ? "B" : "A"}</b> ${s.tokens.map((t) => `<span>${t}</span>`).join("")}</div>`,
    )
    .join("");
  const heat = pair
    .map(
      (s, i) =>
        `<div class="heatLine"><b>${i ? "B" : "A"}</b><div class="heat" aria-hidden="true">${s.vector.map((v) => `<span style="background:var(--${v < 0 ? "pink" : "violet"});opacity:${Math.min(1, Math.abs(v) * 8).toFixed(2)}"></span>`).join("")}</div></div>`,
    )
    .join("");
  return `<div class="angleGrid" aria-live="polite">${scoreDiagram("TF-IDF", tf)}${scoreDiagram("Embedding", sem)}</div>
 <small>Purple is A. Orange is B. A smaller angle means greater similarity. Each diagram preserves the actual angle for that pair. The scores are cosines, not probabilities.</small>
 <div class="sample">${takeaway}</div>
 <h3>1 · What does TF-IDF see?</h3>
 <p>Give every distinct word a position and calculate its weight as in step 6. Here we use <b>All words</b> from these two sentences. Only shared words can contribute to the dot product.</p>
 <div class="formula">Shared words · ${match.length ? match.join(", ") : "None"}<br>Dot product ${fmt(dot(...model.weighted))} ÷ (${fmt(lengthOf(model.weighted[0]))} × ${fmt(lengthOf(model.weighted[1]))}) ≈ <b>${tf.toFixed(3)}</b></div>
 <h3>2 · How does the model read the sentence?</h3>
 <p>A sentence embedding is a list of numbers a trained model produces for a whole sentence. First, MiniLM splits each sentence into pieces called tokens.</p>
 ${tokens}
 <small>[CLS] and [SEP] mark boundaries. A piece starting with ## continues the preceding word.</small>
 <p>During training the model practiced bringing related sentences closer together. It uses surrounding words to give each token a list of numbers that depends on its context.</p>
 <h3>3 · Make one arrow per sentence</h3>
 <p>Average the tokens’ first numbers, then their second numbers, and so on through all 384 positions. Divide the resulting vector by its length to get a unit vector, just as in Chapter 5.</p>
 ${heat}
 <small>Each strip shows 384 values in order. Purple means positive, orange means negative. Stronger color means farther from zero. A single position has no simple label like “sleep”.</small>
 <h3>4 · Inspect the cosine calculation</h3>
 <p>Multiply the numbers at the same position in A and B. Move the slider to inspect one multiplication.</p>
 <label for="coordinate" id="coordinateValue"></label><input id="coordinate" type="range" min="1" max="384" value="1" oninput="inspectCoordinate()" style="--color:var(--violet);--pct:0%">
 <div class="formula" id="productValue"></div>
 <p>Add all 384 products. Both lengths are 1, so dividing by their product leaves the sum unchanged. The embedding cosine is <b>${sem.toFixed(3)}</b>.</p>
 <small>The browser uses all-MiniLM-L6-v2. Saved examples have precomputed vectors from the same quantized model. Your earlier job and résumé edits are preserved in steps 1–6.</small>`;
}
function embeddingCode() {
  const [a, b] = drafts.map((t) => t.trim());
  return `# Run from playground/vectors. See README.md for model setup.
from pathlib import Path
import re
import numpy as np
from generate_embeddings import load_model, encode

texts = ${JSON.stringify([a, b], null, 4)}

# Count the words in the two sentences.
def tokens(text):
    words = re.findall(r"[^\\W_]+", text.lower())
    return ["api" if w == "apis" else w for w in words]

rows = [tokens(text) for text in texts]
terms = sorted(set(rows[0] + rows[1]))
counts = np.array([[row.count(t) for t in terms] for row in rows])
df = (counts > 0).sum(axis=0)
tfidf = counts * (1 + np.log(3 / (1 + df)))

# Use the same model as the offline examples.
model = load_model(Path("model"))
vectors = [encode(t, *model)["vector"] for t in texts]

# Compare the two representations with one formula.
def cosine(a, b):
    size = np.linalg.norm(a) * np.linalg.norm(b)
    return np.dot(a, b) / size if size else None

print("TF-IDF", cosine(*tfidf))
print("Embedding", cosine(*vectors))`;
}
