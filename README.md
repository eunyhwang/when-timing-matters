# When Timing Matters

This repository supports reproducing and extending the research presented in *When Timing Matters: Temporal Nonverbal Features for Intent Recognition and Robot Behaviour in HRI* (HRI '27).

**Pipeline.** In **Phase 1**, we extracted 72 temporal and 14 snapshot features from gaze, gesture and speech, and ran three statistical analyses:

1. **Temporal vs snapshot**: whether temporal features discriminate intents better than snapshot features.
2. **Temporal feature characterisation and cross-modal timing**: which temporal features differ across intents, and how gaze and gesture are timed relative to speech.
3. **Intent pairing analysis**: which temporal features differ within theory-driven intent pairs.

The outputs were a temporal profile of each intent and the significant intent pairs for Phase 2. In **Phase 2**, this information was given to an LLM together with pre-scripted dialogues to generate the robot's responses with temporal information (Temporal ON) and without it (Temporal OFF). We provide a prompt builder so that you can easily create these prompts for your own data.

![Overview of the two-phase pipeline](docs/overview.png)

```
.
├── README.md
├── docs/
│   └── overview.png               pipeline overview
├── features/
│   └── FEATURES.md                1. definitions of the 72 temporal and 14 snapshot features
├── intents/
│   ├── intent_functions.csv       2. speech act function of each intent
│   ├── pairs.csv                     intent pairs, groupings and results
│   └── significant_features.csv      significant features per pair
└── prompts/
    ├── build_prompts.py           3. prompt builder
    ├── feature_descriptions.txt      feature descriptions inserted into prompts
    ├── pairs_example.csv             example input: intent pairs
    ├── scenarios_example.json        example input: scripted dialogue
    └── study_examples/               prompts and responses from our study
```

Feature extraction code and extracted feature values are not included. Phase 1 uses the in-scope subset of [MIntRec 2.0](https://github.com/thuiar/MIntRec2.0) (9,289 utterances, 30 intent classes), which is not redistributed here; please obtain it from the original authors.

## 1. Feature list

[`features/FEATURES.md`](features/FEATURES.md) lists the 72 temporal and 14 snapshot features from three modalities (gaze, gesture and speech) with their definitions, and describes how the event thresholds are derived from the data. You may use them selectively, according to your research purpose.

## 2. Intent pairs

These files list the intents, their speech act function, the pairing used in the analysis, and the results with significant features.

| File | Content |
|---|---|
| [`intents/intent_functions.csv`](intents/intent_functions.csv) | Speech act function of every intent in the groupings, and its G3 arousal group (high, low, or blank if not in G3) |
| [`intents/pairs.csv`](intents/pairs.csv) | All G1 and G2 pairs with the function of each intent, the number of significant temporal features (out of 72), the AUC, and which pairs were used in Phase 2 |
| [`intents/significant_features.csv`](intents/significant_features.csv) | Every significant feature per pair (and for G3), with effect size *r*, *p*-value, and the intent with the higher value |

Intents are grouped by speech act function and by the valence and arousal dimensions of Russell's circumplex model (Russell, 1980):

| Grouping | Definition |
|---|---|
| G1 (valence-based) | Same speech act function, opposite valence |
| G2 (function-based) | Different speech act function, similar valence or arousal |
| G3 (arousal-based) | High-arousal vs low-arousal intent groups |

Pairs were compared with Mann–Whitney *U* tests on each temporal feature (Bonferroni α = .05/72); effect size *r* = 1 − 2*U*/(*n*₁*n*₂). AUC is from logistic regression on all temporal features with 5-fold cross-validation. For Phase 2, the pair with the most significant features was selected from each of G1 and G2, excluding Greet/Leave, whose separation is driven largely by dialogue position: Taunt/Care (G1) and Inform/Advise (G2).

Function labels follow Searle's taxonomy (Searle, 1976) and its verb-level analysis (Searle & Vanderveken, 1985) where an intent corresponds to an analysed speech-act verb (e.g., Thank, Apologise, Inform, Advise); the remaining intents, which either have no direct counterpart in the literature or are used differently in the dataset than in the analysed sense, were labelled by the authors based on the MIntRec 2.0 intent definitions and the data.

## 3. Prompt builder for robot response generation

You can use this with your own data. The builder creates the prompts; you then pass them to the LLM of your choice.

### Prompt structure

| Condition | Content |
|---|---|
| Temporal OFF | Dialogue context, ending with the human's key utterance, and the instruction to respond in 1–2 sentences |
| Temporal ON | The same, plus the target intent's typical values of the temporal features that differ significantly within its intent pair. The intent label is never given to the LLM. |

### Examples from our study

[`prompts/study_examples/`](prompts/study_examples/) contains the prompts and robot responses from our user study. The builder was not used to create them; it applies the same structure to new data, and its wording may differ slightly from the study examples.

### Usage

```bash
pip install numpy pandas scipy
python build_prompts.py --features my_features.csv --label-col Label \
    --pairs pairs_example.csv --scenarios scenarios_example.json \
    --descriptions feature_descriptions.txt --out out/
```

| Input | Format |
|---|---|
| `--features` | CSV, one row per utterance, with an intent label column and one column per temporal feature (see [`features/FEATURES.md`](features/FEATURES.md)) |
| `--pairs` | CSV with columns `intent_a`, `intent_b` (see `pairs_example.csv`) |
| `--scenarios` | JSON with your scripted dialogues; the last turn is the key utterance (see `scenarios_example.json`) |
| `--descriptions` | Plain-language description of each feature, inserted into the prompt (`feature_descriptions.txt`; edit the wording and units to match your extraction) |
| `--system` | Optional text file with a system prompt |

For each pair, the script selects the temporal features that differ significantly between the two intents (Mann–Whitney *U*, two-sided, Bonferroni-corrected over all features), orders them by effect size, and inserts the target intent's median values into its Temporal ON prompt. Each intent must belong to exactly one pair.

Outputs in `--out`: `pair_features.json` (selected features per pair), `intent_profiles.json` (median values per intent), `prompts.jsonl` and `prompts.txt` (the prompts, machine-readable and plain text).

## Citation

```bibtex
@inproceedings{TODO,
  title     = {When Timing Matters: Temporal Nonverbal Features for Intent Recognition and Robot Behaviour in HRI},
  author    = {TODO},
  booktitle = {Proceedings of the 2027 ACM/IEEE International Conference on Human-Robot Interaction (HRI '27)},
  year      = {2027}
}
```

## References 
- Searle, J. R. (1976). A classification of illocutionary acts. *Language in Society*, 5(1), 1–23.
- Searle, J. R., & Vanderveken, D. (1985). *Foundations of Illocutionary Logic*. Cambridge University Press.
- Russell, J. A. (1980). A circumplex model of affect. *Journal of Personality and Social Psychology*, 39(6), 1161–1178.
- Zhang, H., Wang, X., Xu, H., Zhou, Q., Gao, K., Su, J., Zhao, J., Li, W., & Chen, Y. (2024). MIntRec2.0: A large-scale benchmark dataset for multimodal intent recognition and out-of-scope detection in conversations. In The Twelfth International Conference on Learning Representations (ICLR). https://openreview.net/forum?id=nY9nITZQjc
