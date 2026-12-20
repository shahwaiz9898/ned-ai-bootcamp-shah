// Pure calculations shared by the browser and the tests.
function lengthOf(v) {
  return Math.hypot(...v);
}
function times(v, k) {
  return v.map((x) => x * k);
}
function plus(a, b) {
  return a.map((x, i) => x + b[i]);
}
function dot(a, b) {
  return a.reduce((sum, x, i) => sum + x * b[i], 0);
}
function cosine(a, b) {
  const denominator = lengthOf(a) * lengthOf(b);
  return denominator
    ? Math.max(-1, Math.min(1, dot(a, b) / denominator))
    : null;
}

const vocabulary = [
  "Python",
  "SQL",
  "Pandas",
  "Machine learning",
  "API",
  "Docker",
  "Web services",
];
// This small teaching tokenizer keeps letters and digits and folds API/APIs together.
function tokenize(text) {
  return (text.toLowerCase().match(/[\p{L}\p{N}]+/gu) || []).map((t) =>
    t === "apis" ? "api" : t,
  );
}
function termCounts(tokens, terms) {
  return terms.map((term) => {
    const parts = term.toLowerCase().split(" ");
    return tokens.reduce(
      (count, _, i) =>
        count + Number(parts.every((part, j) => tokens[i + j] === part)),
      0,
    );
  });
}
function encode(text) {
  return termCounts(tokenize(text), vocabulary).map((n) => Number(n > 0));
}
function analyzeText(job, resume, allWords = false) {
  const tokens = [tokenize(job), tokenize(resume)];
  const terms = allWords ? [...new Set(tokens.flat())] : vocabulary;
  const counts = tokens.map((list) => termCounts(list, terms));
  const vectors = counts.map((row) => row.map((n) => Number(n > 0)));
  // Smoothed inverse document frequency for this two-document collection.
  const idf = terms.map(
    (_, i) => 1 + Math.log(3 / (1 + vectors[0][i] + vectors[1][i])),
  );
  const weighted = counts.map((row) => row.map((n, i) => n * idf[i]));
  return { tokens, terms, counts, vectors, idf, weighted };
}
if (typeof module !== "undefined")
  module.exports = {
    lengthOf,
    times,
    plus,
    dot,
    cosine,
    encode,
    tokenize,
    analyzeText,
  };
