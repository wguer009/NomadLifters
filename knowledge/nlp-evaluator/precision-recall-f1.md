# Precision / recall / F1 for extraction

## Definitions
- **Precision** = TP / (TP + FP) — "the fraction of relevant instances among the retrieved instances". Of the prices we *showed*, how many are really the day-pass price?
- **Recall** = TP / (TP + FN) — "the fraction of relevant instances that were retrieved". Of the gyms that *publish* a day-pass price, for how many did we find it?
- **F1** = 2·P·R / (P + R) (harmonic mean; F-beta weights recall `beta` times as much as precision).
- Precision and recall usually trade off. For Nomad Lifters, a **wrong price is worse than a missing one** (traveler shows up expecting $15). Report P and R separately; optimise precision for price/hours, recall for amenities.
- Accuracy is misleading with imbalance (most gym pages have *no* day-pass price; predicting "none" everywhere looks accurate). Don't headline accuracy.

## Counting rules for this project (write them down before labeling)
| Field | Unit of evaluation | TP when |
|---|---|---|
| day-pass price | one value per gym (or none) | normalised number equals gold (e.g. `15.0`); `$15` vs `15` = match after normalisation |
| hours | one per gym, or per day | normalised open/close equal; "24/7" == 00:00–24:00 |
| amenities | set of amenity ids per gym | each predicted id in gold set = TP; extra = FP; missing = FN (micro-sum over gyms) |
| spaCy spans (raw NER) | exact char span + label | see spacy-ner-evaluation.md |
A gym with no gold price and no prediction is a true negative — it does not enter P or R. Predicting a price where gold says none = FP.

## scikit-learn
```python
from sklearn.metrics import precision_recall_fscore_support
# precision_recall_fscore_support(y_true, y_pred, *, beta=1.0, labels=None, pos_label=1,
#     average=None, warn_for=(...), sample_weight=None, zero_division='warn')
p, r, f, _ = precision_recall_fscore_support(y_true, y_pred, average="micro", zero_division=0)
```
- `average`: `None` (per class arrays), `'binary'` (default; only `pos_label`), `'micro'` (global TP/FP/FN — use for pooled amenity decisions), `'macro'` (unweighted mean over labels — exposes rare amenities like "pool"), `'weighted'` (by support), `'samples'` (multilabel, per gym).
- `zero_division`: `"warn"` (acts as 0 + warning), `0.0`, `1.0`, `np.nan` (excluded from averages). Set it explicitly; small samples hit 0/0 often.
- For amenity sets, use `MultiLabelBinarizer` -> multilabel indicator arrays, then `average="micro"` / `"samples"`.

Plain-Python version (no sklearn dependency at build time):
```python
def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return round(p, 3), round(r, 3), round(f, 3)
```

## Reporting honestly
- Hand-label a **fixed** sample (e.g. 30–50 gyms across all three cities) *before* tuning; keep a held-out part you never look at while writing rules.
- Report n, TP/FP/FN counts and P/R/F1 per field and per city; with n≈40 a single gym moves a score by ~2.5 points — say so.
- Log every FP/FN with the source sentence in `reports/` (error analysis beats a single number).

## Sources
- https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_fscore_support.html
- https://en.wikipedia.org/wiki/Precision_and_recall
