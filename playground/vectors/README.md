# Vector Playground

How can two people watch different numbers of films yet share the same taste? Use that question to introduce vectors, then put the same calculation to work on text.

Open [index.html](index.html) in a browser after downloading or cloning the repository. The site runs offline. No build, server, account or Python installation is required. To serve it locally from the repository root, run `python3 -m http.server 8000 --directory playground/vectors --bind 127.0.0.1` and open [localhost](http://127.0.0.1:8000/).

## How to use each chapter

Start with the definition and **Why it helps**. Ask the student to predict what will happen before moving a control. Use the worked explanation to trace the current numbers, then discuss **In real life**. Finish with **Try it** and let the student explain their answer before opening **Show answer**.

## A 20-minute teaching route

| Time | Chapters | Ask the class |
| --- | --- | --- |
| 3 min | 1–2 · Ratings and coordinates | Move the tip to [7, 4]. What would [4, 7] mean? Switch to 3D, add horror and rotate the view. Does rotating change the ratings? |
| 5 min | 3–6 · Distance, scaling, normalization and addition | Fly 3 km east and 4 km north. How far away is home? How would you return? |
| 5 min | 7–8 · Dot product and cosine | Double B. What changed? Why can't a zero vector have an angle? |
| 3 min | 9 · Two ways to compare | Predict which viewer is closer to Ali. Switch between Sara and Ahmed and defend a metric. |
| 4 min | 10 · NLP and embeddings | Use the paraphrase button. Why did 75% become 50%? Try a sentence that denies experience. |

Use **Chapters** to jump to a lesson. A link ending in `#chapter-10` opens the text demo directly. Use `#chapter-10-embeddings` to open the sentence comparison directly. In Chapter 1, the starting vector is [7, 4]. Change either number to see how the list and arrow move together. The worked explanations update with the inputs. The 3D rulers use x, y and z in the same order as the sliders. Select **Show code** to copy a NumPy example. For Chapter 10, paste each sample as one line when prompted. The Week 2 Python environment includes NumPy.

Use sliders or type into the number fields as an alternative to dragging. In 3D, start with **Profile**. Change Horror while leaving Action and Comedy alone. Then select **1 Action**, **2 Comedy** and **3 Horror** to follow each move. **Combine** shows how the three moves reach the same endpoint as the single profile arrow. The three components stay separate in the vector. Compare Ali and Sara to see why their equal totals hide different tastes. Drag to rotate the camera and use **Reset view** to restore the angle without changing your numbers. Expand the graph for projection and press Escape to return.

## Two guided experiments

- **Chapter 3** — Ask which route is 7 km before calculating anything. Trace the dashed streets and the 5 km straight flight. Open **Why squares?** to compare two arrangements of the same four triangles. Set one distance to zero and ask why the answers now agree.
- **Chapter 10** — Read the raw texts, inspect the tokens, choose a vocabulary, compare the binary vectors and calculate cosine. **Skills only** uses seven fixed terms. **All words** builds a vocabulary in first-appearance order. **TF-IDF** uses raw counts and smoothed IDF across the two samples. Ask students to predict whether another mention of Python will always increase cosine. In Skills only mode, one, two and three mentions give 60.297%, 63.500% and 62.230%. Compare the dot product and résumé length after each click. Then open **Embeddings** and try the paraphrase to explore the limits of word counts.
- **Show code** — Each example gives the goal and explains its calculations. In Chapters 3 and 5, compare the manual calculation with NumPy’s vector length function. The Chapter 10 example uses the selected vocabulary mode.

## How it works

- `math.js` contains the calculations, tokenizer, shared vocabulary and term weighting. The same term always occupies the same position. Repetition changes the counts used by TF-IDF but leaves the binary vector unchanged. Cosine is undefined when either length is zero.
- `experiments.js` renders the square diagrams and the text walkthrough.
- `app.js` contains lesson content, state, input handling, SVG drawing and the Python examples. Three.js provides the orthographic camera and 3D projection. SVG keeps the projected geometry and text crisp without requiring WebGL.
- The document demo compares term usage. Step 7 runs a quantized MiniLM model in a browser worker and includes prepared examples. Neither method verifies experience or qualifications. Use fictional text. Sentence text stays in memory. Only the theme preference is saved between visits.
- Run `node --test math.test.js` from this directory with Node 20+ to check the calculations. Node is optional for viewing the lessons.

## Third-party assets

The local vendor folder contains Three.js 0.160.1, Lucide icons 1.91.0 and the DM Sans Latin variable font from Fontsource 5.3.1, with their licenses. The Three.js browser bundle was built with esbuild from `export { Vector3, OrthographicCamera } from "three"` using `--bundle --minify --global-name=THREE`.


## Step 7 · Compare sentence embeddings

Open **Chapter 10 → Embeddings**. Type in either box, mix the 12 starter sentences or choose a preset. TF-IDF updates immediately. After a 220 ms typing pause, the browser computes the embedding and refreshes the angle, tokens, heatmaps and coordinate products. The browser calculates cosine twice. TF-IDF uses the two sentences as its collection with the lesson’s **All words** tokenizer. Embedding cosine uses normalized 384-dimensional vectors from [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2). The arcs show the actual angle between the two vectors for each method. Each drawing is local to its pair. It is not a shared map of all sentences.

1. Ask whether “The child is sleeping.” and “A kid takes a nap.” share any words. TF-IDF scores 0.000 while embedding cosine is about 0.818.
2. Select **Negation**. The embedding cosine rises to about 0.923 even though “not” reverses the claim. Ask why a search result might be relevant yet give the wrong answer.
3. Look at **Swapped roles**, then use the coordinate slider to follow one of the 384 products. A coordinate’s sign has no positive or negative sentiment label.

4. Try “My cat is resting on the sofa.” and “A kitten sleeps on a couch.” Change one noun at a time and compare both angles.

The first custom pair loads about 26 MB of local model and runtime assets from `vendor/minilm/`. Keep this folder with the HTML. Direct file access works without a server. Use a modern browser with Web Workers, gzip DecompressionStream and WebAssembly SIMD. If loading fails, TF-IDF and the cached examples remain available. Use short English text. Each field accepts 400 characters and MiniLM sees up to 126 content tokens plus two boundary tokens. Long inputs display a truncation notice. Quantization and browser tokenization can cause slight differences from other model versions.

### Optional Python setup for reproducing the scores

The website needs no setup. For **Show code** in Step 7, run these commands in `playground/vectors` with Python 3.12. The two model files total about 23 MB. They are only needed for local inference and are excluded from Git.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy==2.5.5 onnxruntime==1.32.0 tokenizers==1.0.0
mkdir -p model
base=https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/1110a243fdf4706b3f48f1d95db1a4f5529b4d41
curl -fL "$base/tokenizer.json" -o model/tokenizer.json
curl -fL "$base/onnx/model_quint8_avx2.onnx" -o model/model.onnx
python generate_embeddings.py model "The child is sleeping." "A kid takes a nap."
```

To rebuild `sentences.js`, run `python generate_embeddings.py model` without sentence arguments. The generator skips padding, averages the model’s contextual token vectors and normalizes each result to length one. It saves seven decimal places per value. The browser uses these vectors and their actual model tokens. For new text the browser loads the same quantized weights and applies uncased WordPiece tokenization, mean pooling and normalization locally.

### Rebuild the offline assets

The model and vocabulary come from the pinned MiniLM revision above (Apache 2.0). The worker uses ONNX Runtime Web 1.17.3 (MIT). Licenses and notices are in `vendor/minilm/`. After the Python setup, these commands recreate the compressed scripts that let the app work from a double-clicked HTML file.

```sh
npm install --prefix model/tools --ignore-scripts onnxruntime-web@1.17.3
python pack_browser_model.py model model/tools/node_modules/onnxruntime-web/dist
```
