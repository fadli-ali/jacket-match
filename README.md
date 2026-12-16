# Jacket Match

**Independent demo by Fadli Ali · 40 fictional products · No client data or client work**

A shopper opens a blue denim jacket. Should they see five blue things, or five similar jackets? I reproduced a colour-heavy ranking error and tested two changes using the same model and catalogue.

![Blue denim jacket comparison showing zero jackets before and five after](comparison.png)

## What changed?

1. **Before:** I deliberately repeated colour across tags and collection names, leaving out fabric and cut. The five matches were all blue, including three T-shirts.
2. **Better descriptions:** I put product type, fabric and cut first, and mentioned colour once. Four of the five matches became jackets.
3. **Re-ranking:** I gave extra weight to matching category, fabric and style. All five were jackets, with two denim trucker jackets first.

| Rank | Before | After |
|---|---|---|
| 1 | Blue fleece zip hoodie | Black denim trucker jacket |
| 2 | Blue denim straight jeans | Indigo denim trucker jacket |
| 3 | Blue cotton pocket T-shirt | Olive canvas trucker jacket |
| 4 | Blue linen V-neck T-shirt | Stone denim cropped jacket |
| 5 | Blue jersey boxy T-shirt | Charcoal wool work jacket |

Across all 40 products, same-category matches rose from **106/200** to **185/200** with better descriptions and **200/200** after re-ranking. This measures category consistency on a balanced toy catalogue, not shopper preference or sales. A real store needs a review of its product inputs, inventory and live results.

## Try it

Download the repository using **Code → Download ZIP**, extract it and open **index.html**. Pick any item or use **Show text-only fix** to isolate the effect of re-ranking. The viewer uses precomputed results and works offline.

To regenerate the results with Python 3.12 in a fresh environment:

```sh
python -m pip install -r requirements.txt
python demo.py
```

The first run downloads [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) (Apache 2.0). [Sentence Transformers](https://github.com/huggingface/sentence-transformers) (Apache 2.0) encodes descriptions. [FAISS](https://github.com/facebookresearch/faiss) (MIT) compares normalized vectors by inner product. Each item searches the other 39. The final score adds 0.40 for matching category, 0.12 for fabric and 0.08 for style. These are demo weights, not learned parameters. No product IDs are used to boost results.
