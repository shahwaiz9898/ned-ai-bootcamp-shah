// Four copies of the same right triangle leave equal uncovered areas.
function drawAreas() {
  const [x, y] = a,
    n = x + y;
  const host = $("#areaDemo");
  const button = action(
    areaView ? "Hide squares" : "Why squares?",
    "areaView=1-areaView;drawAreas()",
  );
  if (!areaView || !x || !y) {
    host.innerHTML =
      !x || !y ? "There’s no turn. Both routes follow the same line." : button;
    return;
  }
  const square = (i, j, w, color) =>
    `<rect x="${i}" y="${j}" width="${w}" height="${w}" fill="${color}" opacity=".65"/>`;
  const diagram = (body) =>
    `<svg aria-hidden="true" viewBox="0 0 ${n} ${n}" fill="none" stroke="var(--paper)" stroke-width="${n / 90}"><rect width="${n}" height="${n}" fill="var(--axis)" opacity=".28"/>${body}</svg>`;
  const small = diagram(
    square(0, 0, x, purple) +
      square(x, x, y, teal) +
      `<path d="M${x} 0L${n} ${x}M0 ${x}L${x} ${n}"/>`,
  );
  const large = diagram(
    `<polygon points="${x},0 ${n},${x} ${y},${n} 0,${y}" fill="${purple}" opacity=".65"/>`,
  );
  host.innerHTML = `<div class="proof"><div>${small}<b>${x * x} + ${y * y} km²</b></div><span>=</span><div>${large}<b>${x * x + y * y} km²</b></div></div>
 <p>Both frames are ${n} km wide. Each contains the same four gray triangles. Rearranging them leaves the same colored area. On the right, each side of the tilted square is a flight path.</p>${button}`;
}
const stages = [
  "Raw text",
  "Tokens",
  "Vocabulary",
  "Vectors",
  "Cosine",
  "TF-IDF",
  "Embeddings",
];
function changeStage(i) {
  labStep = i;
  const hash = i === 6 ? "#chapter-10-embeddings" : "#chapter-10";
  if (location.hash !== hash) location.hash = hash;
  docs();
  const next = plot.querySelector('[aria-current="step"]');
  next.focus({ preventScroll: true });
  if (plot.getBoundingClientRect().top < 0)
    plot.scrollIntoView({ block: "start" });
}
function docs() {
  const raw = [$("#jd").value, $("#cv").value];
  const model = analyzeText(...raw, allWords);
  const { terms, tokens, vectors, weighted } = model;
  [a, b] = vectors;
  const score = cosine(a, b),
    shared = dot(a, b);
  const percent = (n) => (n === null ? "Undefined" : fmt(100 * n) + "%");
  const names = ["Job description", "Résumé"];
  const pair = (render) =>
    names
      .map((name, i) => `<div class="sample"><b>${name}</b>${render(i)}</div>`)
      .join("");
  // Only tokenizer output (letters/digits) or fixed terms can enter the markup.
  const chips = (list) =>
    `<div class="chips">${list.map((t) => `<span>${t}</span>`).join("") || "No words yet"}</div>`;
  const next =
    labStep < stages.length - 1
      ? action(
          "Next · " + stages[labStep + 1],
          "changeStage(" + (labStep + 1) + ")",
        )
      : action("Start again", "changeStage(0)");
  const toggle = `<div class="actions"><button aria-pressed="${!allWords}" onclick="allWords=false;docs()">Skills only</button><button aria-pressed="${allWords}" onclick="allWords=true;docs()">All words</button></div>`;
  const table = (title, rows) =>
    `<div class="termTable"><table><thead><tr>${title.map((h) => `<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.join("")}</tbody></table></div>`;
  const vectorsHTML = pair((i) => `<code>${vec(vectors[i])}</code>`);
  let html;
  switch (labStep) {
    case 0:
      html = `<h2>Start with two documents</h2><p>Read both samples. Which skills appear in both? Edit either document and watch the copy here change.</p>${pair((i) => '<p class="raw"></p>')}<p>These are strings of text. To compare them with cosine, we need two lists of numbers with matching positions.</p>`;
      break;
    case 1:
      html = `<h2>Split the text into tokens</h2><p>A token is a small piece of text. Here we lowercase the words, split at spaces and punctuation, and treat “APIs” and “API” as the same word. Other systems may split a word into smaller pieces.</p>${pair((i) => chips(tokens[i]))}<p>Try <b>Repeat Python</b>. Each occurrence gets its own token. You now have ${tokens[0].length} job tokens and ${tokens[1].length} résumé tokens.</p>`;
      break;
    case 2:
      html = `<h2>Give each term a position</h2><p>A vocabulary is one ordered list of terms for both documents. A repeated term still gets just one place. Switch between the two ways of choosing terms.</p>${toggle}
    <p>${allWords ? "Read the job tokens first and then the résumé tokens. Keep each word the first time it appears." : "We chose seven skills in advance. Ignore other words. Two consecutive tokens like “machine” and “learning” can represent one skill. A skill can be absent from both samples."}</p>
    ${chips(terms.map((t, i) => i + 1 + " · " + t))}
    <p>Each vector will have <b>${terms.length} numbers</b>. ${terms.length ? "Position 1 means " + terms[0] + " in both." : "Enter some words to build a vocabulary."}</p>`;
      break;
    case 3:
      html = `<h2>Turn each term into 1 or 0</h2><p>Read down each column. Write 1 for present and 0 for absent. Repeating a word leaves its value at 1. The highlighted rows are matches.</p>${toggle}
    ${table(
      ["Term", "Job", "Résumé"],
      terms.map(
        (t, i) =>
          `<tr class="${a[i] * b[i] ? "hit" : ""}"><td>${i + 1}. ${t}</td><td>${a[i]}</td><td>${b[i]}</td></tr>`,
      ),
    )}
    ${vectorsHTML}`;
      break;
    case 4:
      html = `<h2>Compare the two vectors</h2>${toggle}${vectorsHTML}
    <p><b>1 · Multiply matching entries and add.</b> Only 1 × 1 contributes. The dot product is <b>${shared}</b>.</p>
    ${chips(terms.filter((_, i) => a[i] * b[i])).replace("No words yet", "No shared terms")}
    <p><b>2 · Find both lengths.</b> Square each entry and add. Because 1² = 1 and 0² = 0, the sum is the count of ones.</p>
    <div class="formula">Job √${dot(a, a)} ≈ ${fmt(lengthOf(a))} &nbsp; · &nbsp; Résumé √${dot(b, b)} ≈ ${fmt(lengthOf(b))}</div>
    <p><b>3 · Divide by both lengths.</b></p>
    <div class="formula">${score === null ? "Undefined. A document has no selected terms, so its length is zero." : `${shared} ÷ (√${dot(a, a)} × √${dot(b, b)}) ≈ ${fmt(score)} <b>→ ${percent(score)}</b>`}</div><p>Try changing the vocabulary. The words in the documents stay the same, yet the score can change.</p>`;
      break;
    case 5:
      html = weightLesson(model, toggle, table, percent);
      break;
    case 6:
      html = embeddingLesson();
      break;
  }
  $("#lesson").classList.toggle("semantic", labStep === 6);
  $("#hint").hidden = labStep === 6;
  $(".read").innerHTML = result(
    labStep >= 5
      ? `Presence ${percent(score)} · TF-IDF ${percent(cosine(...weighted))}`
      : percent(score) + (score === null ? "" : " cosine similarity"),
    (allWords ? "All words" : "Skills only") +
      " · " +
      shared +
      " shared terms. " +
      (score === null
        ? "At least one vector has zero length."
        : "This score measures text overlap only."),
  );
  plot.innerHTML = `<div class="docs"><div class="labNav">${stages.map((label, i) => `<button ${i === labStep ? 'aria-current="step"' : ""} onclick="changeStage(${i})">${i + 1} · ${label}</button>`).join("")}</div>
 <div class="labBody">${html}</div>
 <div class="labFoot">${labStep ? action("Previous", "changeStage(" + (labStep - 1) + ")") : ""}${next}</div></div>`;
  if (labStep === 6) initSentenceFields();
  plot
    .querySelectorAll(".raw")
    .forEach((el, i) => (el.textContent = raw[i] || "Empty document"));
}
function textCode() {
  return `import re
import numpy as np

# Step 1. Read the two samples.
texts = [input("Job description: "), input("Résumé: ")]

# Step 2. Keep words and digits. Treat APIs as API.
def tokenize(text):
    words = re.findall(r"[^\\W_]+", text.lower())
    return ["api" if w == "apis" else w for w in words]

tokens = [tokenize(text) for text in texts]
print("Tokens", tokens)

# Step 3. Give both documents the same column order.
terms = ${allWords ? "list(dict.fromkeys(tokens[0] + tokens[1]))" : JSON.stringify(vocabulary.map((t) => t.toLowerCase()))}
print("Vocabulary", terms)

# Step 4. Count matching words, including multi-word skills.
def count(words, term):
    parts = term.split()
    return sum(words[i:i+len(parts)] == parts
               for i in range(len(words)))

counts = np.array([[count(words, t) for t in terms]
                   for words in tokens])
vectors = (counts > 0).astype(int)  # present = 1, absent = 0
print("Vectors", vectors)

# Step 5. Compare directions. Zero length has no direction.
def similarity(a, b):
    lengths = np.linalg.norm(a) * np.linalg.norm(b)
    if lengths == 0:
        return "undefined"
    return f"{np.dot(a, b) / lengths:.3%}"

print("Cosine", similarity(*vectors))

# Step 6. TF is the raw count. DF counts documents, not mentions.
print("Term counts", counts)
df = vectors.sum(axis=0)
# np.log is the natural logarithm. Add one for smoothing.
idf = 1 + np.log((1 + len(texts)) / (1 + df))
weighted = counts * idf
for i, term in enumerate(terms):
    print(term, "DF", df[i], "IDF", round(idf[i], 3),
          "job and résumé weights", weighted[:, i].round(3))
print("TF-IDF cosine", similarity(*weighted))

# Repeat just Python and observe the change in direction.
if "python" in terms:
    i = terms.index("python")
    if counts[1, i] > 0:  # same documents contain Python
        for n in [1, 2, 3, 5]:
            trial = weighted[1].copy()
            trial[i] = n * idf[i]
            print("Python count", n, "cosine", similarity(weighted[0], trial))`;
}

// Vary a single count while keeping both documents and the other weights fixed.
function weightLesson(model, toggle, table, percent) {
  const { terms, counts, vectors, weighted, idf } = model;
  const [job, cv] = weighted;
  const index = terms.findIndex((term) => term.toLowerCase() === "python");
  const mentions = counts[1][index] ?? 0;
  const presence = cosine(...vectors);
  const score = cosine(job, cv);
  const scoreText =
    score === null
      ? "At least one vector has zero length. Add a term to each document to compare them."
      : `${fmt(dot(job, cv))} ÷ (${fmt(lengthOf(job))} × ${fmt(lengthOf(cv))}) ≈ <b>${percent(score)}</b>`;
  const rows = terms.map((term, i) => {
    const df = vectors[0][i] + vectors[1][i];
    if (!df) return "";
    return `<tr class="${i === index ? "hit" : ""}"><td>${term}</td><td>${df}</td><td>${fmt(idf[i])}</td><td>${fmt(job[i])}</td><td>${fmt(cv[i])}</td></tr>`;
  });
  const i = terms.findIndex((_, j) => vectors[0][j] + vectors[1][j] === 1);
  const rare = i < 0 ? "A term in only one text" : terms[i];
  const common = terms.findIndex((_, j) => vectors[0][j] && vectors[1][j]);
  const shared = common < 0 ? "A term in both texts" : terms[common];
  const oneMore = analyzeText(
    $("#jd").value,
    $("#cv").value + " Python",
    allWords,
  );
  const after = cosine(...oneMore.weighted);
  const direction =
    score === null || after === null
      ? ""
      : Math.abs(after - score) < 1e-10
        ? "stays the same"
        : after > score
          ? "rises"
          : "falls";
  const canRepeat = $("#cv").value.length + 7 <= $("#cv").maxLength;
  const experiment =
    mentions > 0 && score !== null
      ? `
    <div class="weightChart" aria-label="What if only the Python count changed?">
    ${[...new Set([1, 2, 3, 5, mentions])]
      .sort((a, b) => a - b)
      .map((n) => {
        const trial = cv.slice();
        trial[index] = n * idf[index];
        const similarity = cosine(job, trial);
        return `<div class="scoreRow ${n === mentions ? "current" : ""}"><span>${n}× Python</span><div><div style="width:${similarity * 100}%"></div></div><span>${percent(similarity)}</span></div>`;
      })
      .join("")}</div>`
      : "";
  return `<h2>Why do some words carry more weight?</h2>
    <p>Imagine searching job ads for “Python”. A résumé that mentions Python once and one that mentions it five times both get a 1 for Python. <b>TF-IDF</b> lets repetition matter while giving less weight to words that appear everywhere.</p>
    ${toggle}
    <h3>1 · Count mentions in each document</h3>
    <p><b>Term frequency (TF)</b> is how often a term appears. We use the raw count. Count Python in each text. The job has <b>${counts[0][index] ?? 0}</b> and the résumé has <b>${mentions}</b>.</p>
    <h3>2 · Check how rare each term is</h3>
    <p><b>Document frequency (DF)</b> counts documents containing the term. Five mentions in one résumé still count as one document. <b>Inverse document frequency (IDF)</b> gives a larger multiplier to terms in fewer documents.</p>
    <div class="formula"><b>IDF = 1 + ln((1 + N) ÷ (1 + DF))</b>
    <p>N is the number of documents, here 2. “ln” is the natural logarithm. It keeps rare words from getting enormous multipliers. Adding 1 inside the fraction avoids dividing by zero. Adding 1 outside gives common words a baseline weight of 1.</p>
    <p><b>${shared}</b> · 1 + ln(3 ÷ 3) = <b>1</b></p>
    <p><b>${rare}</b> · 1 + ln(3 ÷ 2) ≈ <b>1.405</b></p></div>
    <small>We use two documents so you can check the arithmetic. A job search engine could estimate rarity across thousands of postings.</small>
    <h3>3 · Multiply the count by the multiplier</h3>
    <p><b>Weight = TF × IDF.</b> ${index < 0 ? "Add Python to the résumé to see its weight." : `For Python in the résumé, ${mentions} × ${fmt(idf[index])} ≈ <b>${fmt(cv[index])}</b>.`} A missing term always gets zero. ${i < 0 ? "" : `For ${rare} in the ${counts[0][i] ? "job" : "résumé"}, ${counts[0][i] + counts[1][i]} × 1.405 ≈ <b>${fmt(weighted[0][i] + weighted[1][i])}</b>.`}</p>
    ${table(["Term", "DF", "IDF", "Job", "Résumé"], rows)}
    <small>The last two columns are the weighted vectors. Terms missing from both texts are hidden.</small>
    <h3>4 · Compare the weighted vectors</h3>
    <p>Use the cosine formula from step 5. Divide the dot product by the two vector lengths multiplied together.</p>
    <div class="formula">${scoreText}</div>
    <h3>5 · What if we repeat Python?</h3>
    <p>${experiment ? "Each row changes only the résumé’s Python count. The highlighted row is your current text." : "Add Python to the résumé and give the job at least one recognized term to compare different counts."}</p>
    ${experiment}
    <div class="actions"><button onclick="repeatPython()" ${canRepeat ? "" : "disabled"}>Add one Python</button><button onclick="restoreTexts()">Restore samples</button></div>
    <p>${!canRepeat ? "The résumé is at its length limit. Shorten it to add another word." : direction ? `With one more mention, weighted cosine <b>${direction}</b> (${percent(score)} → ${percent(after)}).` : "A score needs two nonzero vectors."} ${mentions ? `Python already has a 1, so the presence score stays ${percent(presence)}. Its IDF also stays fixed.` : "The first mention can change both presence and IDF."}</p>
    ${
      mentions && direction && counts[0][index]
        ? `<div class="sample"><b>Follow the next calculation</b>
    <p>One more Python raises its résumé weight from ${fmt(cv[index])} to ${fmt(cv[index] + 1)}. The job stays the same.</p>
    <p>Dot product &nbsp; ${fmt(dot(job, cv))} → ${fmt(dot(...oneMore.weighted))}<br>Résumé length &nbsp; ${fmt(lengthOf(cv))} → ${fmt(lengthOf(oneMore.weighted[1]))}</p>
    <p>The score ${direction} because ${after > score + 1e-10 ? "the dot product grows faster in percentage terms than the résumé length" : after < score - 1e-10 ? "the résumé length grows faster in percentage terms than the dot product" : "both grow in the same proportion"}.</p></div>`
        : ""
    }
    <p>Repeating just Python pulls the résumé arrow toward the Python axis. That can bring it closer to the job’s direction at first. Too many repetitions can pull it past the best mix of skills. Doubling <em>every</em> count would only stretch the arrow, leaving cosine unchanged.</p>
    <small>Repetition changes a text score. It provides no proof of skill.</small>`;
}
function repeatPython() {
  const cv = $("#cv");
  if (cv.value.length + 7 > cv.maxLength) return;
  cv.value += " Python";
  update();
}
function restoreTexts() {
  for (const id of ["#jd", "#cv"]) $(id).value = $(id).defaultValue;
  allWords = false;
  update();
}
