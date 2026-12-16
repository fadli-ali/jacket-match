"""Compare two product representations and a transparent re-ranking step."""
import csv
import json
import os
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent
MODEL = 'sentence-transformers/all-MiniLM-L6-v2'
K = 5


def describe(p, structured):
    c, f, s, t = (p[k].lower() for k in ('colour', 'fabric', 'style', 'category'))
    if structured:
        return f'Product type: {t}. Material: {f}. Cut: {s}. A {s} {f} {t}. Colour: {c}.'
    # Deliberately skewed feed: overlapping merchandising fields repeat the colour.
    return (f'{c} {t}. Colour: {c}. Shade: {c}. Collection: {c} essentials. '
            f'Tags: {c} clothing, {c} outfits, {c} fashion. Shop the {c} collection.')


def retrieve(model, items, structured):
    texts = [describe(p, structured) for p in items]
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    vectors = np.ascontiguousarray(vectors, dtype='float32')
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    # Exhaustive candidate pool is intentional for this small catalog.
    scores, ids = index.search(vectors, len(items))
    return [[(int(j), float(v)) for j, v in zip(row, vals) if j != i]
            for i, (row, vals) in enumerate(zip(ids, scores))]


def rerank(items, i, candidates):
    def score(pair):
        j, cosine = pair
        bonus = sum(weight for key, weight in [('category', 0.40), ('fabric', 0.12), ('style', 0.08)]
                    if items[i][key] == items[j][key])
        return cosine + bonus
    return sorted(candidates, key=score, reverse=True)


def main():
    with (ROOT / 'catalog.csv').open(encoding='utf-8') as f:
        items = list(csv.DictReader(f))
    model = SentenceTransformer(os.environ.get('MODEL_PATH', MODEL), device='cpu')
    before = retrieve(model, items, False)
    structured = retrieve(model, items, True)
    after = [rerank(items, i, row) for i, row in enumerate(structured)]
    data = {'items': items}
    for name, rows in [('before', before), ('structured', structured), ('after', after)]:
        top = [[j for j, _ in row[:K]] for row in rows]
        assert all(len(set(row)) == K and i not in row for i, row in enumerate(top))
        data[name] = top
        hits = sum(items[i]['category'] == items[j]['category']
                   for i, row in enumerate(top) for j in row)
        print(name, hits, '/', len(top)*K, [j+1 for j in top[0]])
    assert any(items[j]['category']=='T-shirt' and items[j]['colour']=='Blue' for j in data['before'][0])
    assert all(items[j]['category']=='Jacket' for j in data['after'][0])
    (ROOT / 'results.json').write_text(json.dumps(data, indent=2)+'\n')
    template = (ROOT / 'template.html').read_text(encoding='utf-8')
    (ROOT / 'index.html').write_text(template.replace('/*DATA*/',json.dumps(data)),encoding='utf-8')


if __name__ == '__main__':
    main()
