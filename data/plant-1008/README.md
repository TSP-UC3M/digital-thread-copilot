# Generated plant (`data/plant-240` and `data/plant-1008`)

Version 3, plan step V3-L. Two large digital threads of a water treatment plant **that does not exist**, written by
`scripts/generate_plant.py` from a fixed seed. They measure what the size of the thread changes, for the copilot and
for a model that reads the text. They say nothing about the quality of real requirements.

| Folder | Areas | Requirements | Use |
| --- | --- | --- | --- |
| `data/plant-240` | 5 | 240 | point in the middle of the curve |
| `data/plant-1008` | 21 | 1,008 | large thread of the verdict (recall of C against R2) |

- The first areas of both folders are the same: the large thread contains the smaller one.
- Same layout as `data/gpca-xl`. The reference links (`gold-links.csv`) are known by construction and checked against
  the graph; author `script`, no reviewer.
- No test case was executed: every result is recorded as not run, and none is invented.
- Limits: the texts follow six templates, more regular than those of a real project; the modules look alike, as in a
  product line, so a reader of the text must tell close names apart.

Never edit these files by hand: change the script, then run

```
python scripts/generate_plant.py
python scripts/generate_plant.py --check
```
