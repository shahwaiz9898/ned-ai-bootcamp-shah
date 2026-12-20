const test = require("node:test");
const assert = require("node:assert/strict");
const { lengthOf, times, plus, dot, cosine, encode } = require("./math");
test("the two trips cancel", () =>
  assert.deepEqual(plus([3, 1], [-3, -1]), [0, 0]));
test("3D magnitude and normalization", () => {
  const a = [3, 4, 12];
  assert.equal(lengthOf(a), 13);
  assert.equal(lengthOf(times(a, 1 / 13)), 1);
});
test("scaling changes the dot product but positive scaling preserves cosine", () => {
  const a = [3, 4];
  assert.equal(dot(a, [6, 8]), 50);
  assert.equal(cosine(a, [6, 8]), 1);
  assert.equal(cosine(a, [4, 3]), 0.96);
  assert.equal(cosine(a, [-4, 3]), 0);
  assert.equal(cosine(a, [-3, -4]), -1);
  assert.equal(cosine(a, [0, 0]), null);
});
test("matching uses whole terms and handles empty documents", () => {
  assert.deepEqual(
    encode("NoSQL and Pythonic API machine   LEARNING"),
    [0, 0, 0, 1, 1, 0, 0],
  );
  const jd = encode("Python SQL Pandas APIs");
  assert.equal(cosine(jd, encode("built APIs with Python SQL Docker")), 0.75);
  assert.equal(
    cosine(jd, encode("developed web services with Python SQL Docker")),
    0.5,
  );
  assert.equal(cosine(jd, encode("")), null);
});
const { tokenize, analyzeText } = require("./math");
test("a turn makes the direct trip shorter, a straight route has equal lengths", () => {
  assert.equal(lengthOf([3, 4]), 5);
  assert.equal(lengthOf([3, 0]), 3);
});
test("shared vocabulary keeps the same positions and folds APIs into API", () => {
  assert.deepEqual(tokenize("SQL, APIs. SQL!"), ["sql", "api", "sql"]);
  const m = analyzeText("Python, SQL", "SQL APIs Python", true);
  assert.deepEqual(m.terms, ["python", "sql", "api"]);
  assert.deepEqual(m.vectors, [
    [1, 1, 0],
    [1, 1, 1],
  ]);
  assert.equal(m.idf[0], 1);
  assert.equal(m.idf[2], 1 + Math.log(1.5));
});
test("term repetition changes weights and keeps presence constant", () => {
  const first = analyzeText("Python SQL Pandas API", "SQL APIs Python Docker");
  const more = analyzeText(
    "Python SQL Pandas API",
    "SQL APIs Python Docker Python",
  );
  assert.deepEqual(first.vectors, more.vectors);
  assert.equal(cosine(...first.vectors), 0.75);
  assert.notEqual(cosine(...first.weighted), cosine(...more.weighted));
  assert.equal(cosine(...analyzeText("", "", true).vectors), null);
});
test("the starter TF-IDF example peaks at two Python mentions", () => {
  const job = "We need Python, SQL, Pandas and experience building APIs.";
  const actual = [1, 2, 3, 5].map((n) => {
    const model = analyzeText(
      job,
      "I built APIs with Python, SQL and Docker." + " Python".repeat(n - 1),
    );
    assert.equal(model.idf[0], 1);
    assert.equal(model.weighted[1][0], n);
    assert.equal(cosine(...model.vectors), 0.75);
    return (cosine(...model.weighted) * 100).toFixed(3);
  });
  assert.deepEqual(actual, ["60.297", "63.500", "62.230", "58.301"]);
});
test("prepared embeddings are unit vectors and preserve the lesson comparisons", () => {
  const data = require("node:vm").runInNewContext(
    require("node:fs").readFileSync(__dirname + "/sentences.js", "utf8") +
      "\nsentences",
  );
  assert.equal(data.length, 12);
  for (const s of data) {
    assert.equal(s.vector.length, 384);
    assert.ok(Math.abs(lengthOf(s.vector) - 1) < 1e-6);
    assert.equal(s.tokens[0], "[CLS]");
    assert.equal(s.tokens.at(-1), "[SEP]");
  }
  const [a, b, c] = data;
  assert.equal(cosine(...analyzeText(a.text, b.text, true).weighted), 0);
  assert.equal(cosine(a.vector, b.vector).toFixed(3), "0.818");
  assert.equal(cosine(a.vector, c.vector).toFixed(3), "0.923");
});
