// A Blob worker and classic scripts also work when index.html is opened via file://.
function miniWorker() {
  let session, vocab;
  async function unpack(base64, type) {
    const binary = atob(base64);
    const data = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) data[i] = binary.charCodeAt(i);
    const stream = new Blob([data])
      .stream()
      .pipeThrough(new DecompressionStream("gzip"));
    return new Response(stream, { headers: { "Content-Type": type } });
  }
  async function init(assets) {
    const runtime = URL.createObjectURL(
      await (await unpack(assets.runtime, "text/javascript")).blob(),
    );
    importScripts(runtime);
    URL.revokeObjectURL(runtime);
    const wasm = URL.createObjectURL(
      await (await unpack(assets.wasm, "application/wasm")).blob(),
    );
    ort.env.wasm.numThreads = 1;
    ort.env.wasm.simd = true;
    ort.env.wasm.wasmPaths = { "ort-wasm-simd.wasm": wasm };
    const words = await (await unpack(assets.words, "application/json")).json();
    vocab = new Map(words.map((w, i) => [w, i]));
    const bytes = await (
      await unpack(assets.weights, "application/octet-stream")
    ).arrayBuffer();
    session = await ort.InferenceSession.create(new Uint8Array(bytes), {
      executionProviders: ["wasm"],
    });
    URL.revokeObjectURL(wasm);
  }
  // Uncased BERT basic tokenization followed by greedy longest-match WordPiece.
  function split(text) {
    const clean = text
      .replace(/[\t\n\r\p{Zs}]/gu, " ")
      .replace(/[\p{C}\uFFFD]/gu, "")
      .replace(/([\p{Script=Han}\p{P}!-/:-@\[-`{-~])/gu, " $1 ")
      .toLowerCase()
      .normalize("NFD")
      .replace(/\p{Mn}/gu, "");
    const pieces = [];
    for (const word of clean.split(/\s+/).filter(Boolean)) {
      const letters = Array.from(word),
        parts = [];
      let start = 0;
      while (start < letters.length && letters.length <= 100) {
        let end = letters.length;
        for (; end > start; end--) {
          const part = (start ? "##" : "") + letters.slice(start, end).join("");
          if (vocab.has(part)) {
            parts.push(part);
            break;
          }
        }
        if (end === start) break;
        start = end;
      }
      pieces.push(...(start === letters.length ? parts : ["[UNK]"]));
    }
    return {
      tokens: ["[CLS]", ...pieces.slice(0, 126), "[SEP]"],
      truncated: pieces.length > 126,
    };
  }
  async function encode(text) {
    const { tokens, truncated } = split(text);
    const tensor = (data) =>
      new ort.Tensor("int64", BigInt64Array.from(data, BigInt), [
        1,
        tokens.length,
      ]);
    const result = await session.run({
      input_ids: tensor(tokens.map((t) => vocab.get(t))),
      attention_mask: tensor(tokens.map(() => 1)),
      token_type_ids: tensor(tokens.map(() => 0)),
    });
    const states = result[session.outputNames[0]].data;
    const pooled = Array(384).fill(0);
    for (let i = 0; i < states.length; i++)
      pooled[i % 384] += states[i] / tokens.length;
    const length = Math.hypot(...pooled);
    if (!Number.isFinite(length) || !length)
      throw Error("Invalid model output");
    return { text, tokens, truncated, vector: pooled.map((n) => n / length) };
  }
  self.onmessage = async ({ data }) => {
    try {
      if (data.assets) {
        await init(data.assets);
        self.postMessage({ ready: true });
        return;
      }
      self.postMessage({ id: data.id, item: await encode(data.text) });
    } catch (err) {
      self.postMessage({ error: String(err) });
    }
  };
}

let modelPromise,
  nextRequest = 0;
function loadMiniModel() {
  if (modelPromise) return modelPromise;
  modelPromise = new Promise((resolve, reject) => {
    window.miniAssets = {};
    const pending = new Map();
    const url = URL.createObjectURL(
      new Blob(["(", miniWorker.toString(), ")()"], {
        type: "text/javascript",
      }),
    );
    const worker = new Worker(url);
    URL.revokeObjectURL(url);
    const fail = (err) => {
      worker.terminate();
      modelPromise = null;
      reject(err);
      pending.forEach((p) => p.reject(err));
      pending.clear();
    };
    worker.onerror = fail;
    worker.onmessage = ({ data }) => {
      if (data.error) return fail(Error(data.error));
      if (data.ready) {
        resolve(
          (text) =>
            new Promise((resolve, reject) => {
              const id = ++nextRequest;
              pending.set(id, { resolve, reject });
              worker.postMessage({ id, text });
            }),
        );
      } else {
        pending.get(data.id)?.resolve(data.item);
        pending.delete(data.id);
      }
    };
    Promise.all(
      ["weights", "runtime", "words", "wasm"].map(
        (name) =>
          new Promise((ok, bad) => {
            const script = document.createElement("script");
            script.src = "vendor/minilm/" + name + ".js";
            script.onload = () => {
              script.remove();
              ok();
            };
            script.onerror = () => {
              script.remove();
              bad(Error("Missing " + name));
            };
            document.head.append(script);
          }),
      ),
    )
      .then(() => {
        worker.postMessage({ assets: window.miniAssets });
        delete window.miniAssets;
      })
      .catch(fail);
  });
  return modelPromise;
}
