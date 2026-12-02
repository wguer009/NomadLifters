"""NLP quality report (owner: nlp-evaluator). Compares site/data/gyms.json with data/eval/labels.json.

Writes reports/evaluation.md and reports/evaluation.json.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
gyms = {g["id"]: g for g in json.loads((ROOT / "site/data/gyms.json").read_text())}
labels = json.loads((ROOT / "data/eval/labels.json").read_text())
if isinstance(labels, list):
    labels = {x["id"]: x for x in labels}


tp = fp = fn = tn = 0
price_errors = []
a_tp = a_fp = a_fn = 0
amen_errors = []
for gid, lab in labels.items():
    g = gyms.get(gid)
    if not g:
        continue
    pred = (g["spacy"]["day_pass"] or {}).get("price")
    gold = lab.get("day_pass_price")
    if pred is not None and gold is not None and abs(pred - gold) <= 1:
        tp += 1
    else:
        if pred is not None:
            fp += 1
        if gold is not None:
            fn += 1
        if pred is None and gold is None:
            tn += 1
        else:
            price_errors.append((g["name"], gold, pred, (g["spacy"]["day_pass"] or {}).get("evidence", "")))
    P, G = set(g["spacy"]["amenities"]), set(lab.get("amenities", []))
    a_tp += len(P & G); a_fp += len(P - G); a_fn += len(G - P)
    if P != G:
        amen_errors.append((g["name"], sorted(G - P), sorted(P - G)))

def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return round(p, 3), round(r, 3), round(f, 3)

n = sum(1 for k in labels if k in gyms)
pp, pr, pf = prf(tp, fp, fn)
ap, ar, af = prf(a_tp, a_fp, a_fn)
res = {"n_labeled": n, "day_pass_price": {"precision": pp, "recall": pr, "f1": pf, "tp": tp, "fp": fp, "fn": fn, "both_none": tn},
       "amenities_micro": {"precision": ap, "recall": ar, "f1": af}}
(ROOT / "reports").mkdir(exist_ok=True)
(ROOT / "reports/evaluation.json").write_text(json.dumps(res, indent=1))
lines = [f"# NLP evaluation (spaCy extraction vs. {n} hand-labeled gyms)", "",
         "| Task | Precision | Recall | F1 |", "|---|---|---|---|",
         f"| Day-pass price (within $1) | {pp} | {pr} | {pf} |",
         f"| Amenities (micro) | {ap} | {ar} | {af} |", "",
         f"Day-pass: {tp} correct, {fp} wrong/extra, {fn} missed, {tn} correctly 'not listed'.", "",
         "## Price errors (gold vs. predicted)", ""]
lines += [f"- **{nm}**: gold {gold}, predicted {pred}. Evidence: “{ev[:140]}”" for nm, gold, pred, ev in price_errors[:12]] or ["- none"]
lines += ["", "## Amenity errors (missed / extra)", ""]
lines += [f"- **{nm}**: missed {m or '—'}; extra {x or '—'}" for nm, m, x in amen_errors[:12]] or ["- none"]
(ROOT / "reports/evaluation.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines[:8]))
