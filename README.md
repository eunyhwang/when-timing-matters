# When Timing Matters: Temporal Nonverbal Features for Intent Recognition and Robot Behaviour in HRI

This repository accompanies the HRI '27 paper *When Timing Matters*. It contains
(1) research materials for the paper and (2) a framework for replicating our approach to temporally informed robot responses with your own data.

'''
.
├── README.md
├── docs/
│   ├── overview.png                   study pipeline (Section 1)
│   └── framework.png                  framework: inputs, steps, outputs (Section 2)
├── supplementary/
│   ├── FEATURES.md                    72 temporal + 14 snapshot features: definitions, threshold procedures
│   ├── intent_functions.csv           speech act function of each intent
│   ├── pairs.csv                      groupings, pairs, n significant features, AUC, Phase 2 selection
│   └── significant_features.csv       significant features per pair (r, p, direction)
└── framework/
    ├── build_prompts.py               prompt builder
    ├── feature_descriptions.txt       feature descriptions inserted into prompts
    ├── features_template.csv          column layout for your extracted features
    ├── pairs_example.csv              example input: intent pairs
    └── scenarios_example.json         example input: scripted dialogue
'''

## 1. Research materials

![Study pipeline](docs/overview.png)

In Phase 1, we extracted 72 temporal and 14 snapshot features from gaze, gesture and
speech in MIntRec 2.0 (Zhang et al., 2024) and ran three analyses: temporal vs snapshot
features, temporal feature characterisation and cross-modal timing, and intent pairing.
The outputs, a temporal profile per intent and the intent pairs, were used in Phase 2 to
generate robot responses with (Temporal ON) and without (Temporal OFF) temporal information.

### Features
[`materials/FEATURES.md`](materials/FEATURES.md): definitions of all 86 features
and how event thresholds are derived from the data.

### Intent functions, pairing and results
- [`intent_functions.csv`](materials/intent_functions.csv): speech act function of each intent.
- [`pairs.csv`](materials/intent_pairs.csv): all pairs with groupings, number of significant
  features, AUC, and Phase 2 selection.
- [`significant_features.csv`](materials/significant_features.csv): every significant
  feature per pair, with effect size r, p-value, and the intent with the higher value.

| Grouping | Definition |
|---|---|
| G1 (valence-based) | Same speech act function, opposite valence |
| G2 (function-based) | Different speech act function, similar valence or arousal |
| G3 (arousal-based) | High- vs low-arousal intent groups |

Function labels follow Searle's taxonomy (Searle, 1976) and its verb-level analysis
(Searle & Vanderveken, 1985) where an intent corresponds to an analysed speech-act verb;
the remaining intents, which either have no direct counterpart in the literature or are
used differently in the dataset than in the analysed sense, were labelled by the authors
based on the MIntRec 2.0 intent definitions and the data.

## 2. Framework: robot responses from your own data

![Framework](docs/framework.png)

The prompt builder turns your extracted features, intent pairs and scripted dialogues
into Temporal OFF and Temporal ON prompts, which you pass to an LLM of your choice.

| Condition | Prompt content |
|---|---|
| Temporal OFF | Dialogue context ending with the key utterance, and the instruction to respond in 1–2 sentences |
| Temporal ON | The same, plus the target intent's typical values of the temporal features that differ significantly within its pair. The intent label is never given to the LLM. |

### Usage
```bash
pip install numpy pandas scipy
cd framework
python build_prompts.py --features features.csv --label-col Label \
    --pairs pairs_example.csv --scenarios scenarios_example.json --out out/
```
features.csv is your own file of extracted features (extraction code is not included); see FEATURES.md for definitions and features_template.csv for the column names.

[inputs table]

### Example from our study
**Scenario:** [dialogue]
**Temporal OFF prompt:** ... → **Response:** ...
**Temporal ON prompt (Taunt):** ... → **Response:** ...
**Temporal ON prompt (Care):** ... → **Response:** ...

## Citation
## References
