# When Timing Matters: Temporal Nonverbal Features for Intent Recognition and Robot Behaviour in HRI

This repository accompanies the HRI '27 paper *When Timing Matters*. It contains
(1) research materials for the paper and (2) a framework for replicating our approach to temporally informed robot responses with your own data.

```
.
├── README.md
├── docs/
│   ├── overview.png                   study pipeline (Section 1)
│   └── framework.png                  framework: inputs, steps, outputs (Section 2)
├── research_materials/
│   ├── features.md                    72 temporal + 14 snapshot features: definitions, threshold procedures
│   ├── intent_functions.csv           speech act function of each intent
│   ├── intent_pairs.csv               groupings, pairs, n significant features, AUC, Phase 2 selection
│   └── significant_features.csv       significant features per pair (r, p, direction)
└── framework/
    ├── build_prompts.py               prompt builder
    ├── feature_descriptions.txt       feature descriptions inserted into prompts
    ├── features_template.csv          column layout for your extracted features
    ├── pairs_example.csv              example input: intent pairs
    └── scenarios_example.json         example input: scripted dialogue
```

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

```mermaid
flowchart TD
    subgraph IN["Inputs"]
        FEAT["features.csv<br/>your extracted features<br/>(see FEATURES.md, features_template.csv)"]
        PAIRS["pairs_example.csv<br/>(or intent_pairs.csv, or your own pairs)"]
        SCEN["scenarios_example.json<br/>(or your own scenarios)"]
        DESC["feature_descriptions.txt<br/>plain-language feature descriptions"]
        SYS["system prompt<br/>(optional)"]
    end

    subgraph BUILD["build_prompts.py"]
        SEL["1. Select features per pair<br/>significant temporal features<br/>Mann–Whitney U, Bonferroni, ordered by effect size"]
        PROF["2. Profile per intent<br/>median value of each selected feature"]
        ASM["3. Assemble prompts<br/>Temporal OFF: dialogue only<br/>Temporal ON: dialogue + intent profile<br/>(intent label never shown)"]
        SEL --> PROF --> ASM
    end

    subgraph OUT["Outputs (--out)"]
        PF["pair_features.json<br/>selected features per pair"]
        IP["intent_profiles.json<br/>median values per intent"]
        PR["prompts.jsonl / prompts.txt<br/>Temporal OFF and ON prompts"]
    end

    LLM["LLM of your choice"]

    subgraph RESP["Robot responses"]
        RA["Response A<br/>Temporal OFF"]
        RB["Response B<br/>Temporal ON, intent 1"]
        RC["Response C<br/>Temporal ON, intent 2"]
    end

    FEAT --> SEL
    PAIRS --> SEL
    FEAT --> PROF
    SCEN --> ASM
    DESC --> ASM
    SYS -.-> ASM

    SEL --> PF
    PROF --> IP
    ASM --> PR

    PR --> LLM
    LLM --> RA
    LLM --> RB
    LLM --> RC

    classDef repo fill:#FFDCA7,stroke:#B97A2A,color:#2B2B2B
    classDef user fill:#D9D6CF,stroke:#8A867E,color:#2B2B2B
    class PAIRS,SCEN,DESC repo
    class FEAT,SYS,PF,IP,PR,RA,RB,RC user
```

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
| Input | Format |
|---|---|
| `--features` | Your own extracted features (extraction code is not included): CSV, one row per utterance, with an intent label column and one column per temporal feature (see [`FEATURES.md`](materials/FEATURES.md) and [`features_template.csv`](framework/features_template.csv)) |
| `--pairs` | CSV with columns `intent_a`, `intent_b` (see [`pairs_example.csv`](framework/pairs_example.csv)) |
| `--scenarios` | JSON with your scripted dialogues; the last turn is the key utterance (see [`scenarios_example.json`](framework/scenarios_example.json)) |
| `--descriptions` | Plain-language description of each feature, inserted into the prompt ([`feature_descriptions.txt`](framework/feature_descriptions.txt); edit the wording and units to match your extraction) |
| `--system` | Optional text file with a system prompt |

For each pair, the script selects the temporal features that differ significantly between the two intents (Mann–Whitney U, two-sided, Bonferroni-corrected over all features), orders them by effect size, and inserts the target intent's median values into its Temporal ON prompt. Each intent must belong to exactly one pair.

Outputs in --out: pair_features.json (selected features per pair), intent_profiles.json (median values per intent), prompts.jsonl and prompts.txt (the prompts, machine-readable and plain text).

### Example from our study
<img width="966" height="635" alt="Screenshot 2026-12-18 135305" src="https://github.com/user-attachments/assets/80f3e1aa-0796-4f58-bb1b-05e2918c04d5" />
<img width="995" height="805" alt="Screenshot 2026-12-18 135318" src="https://github.com/user-attachments/assets/1b067dbd-e959-49eb-9499-1f81c03dc145" />

## Citation

If you use this repository, please cite:

```bibtex
@inproceedings{TODO,
  title     = {When Timing Matters: Temporal Nonverbal Features for Intent Recognition and Robot Behaviour in HRI},
  author    = {TODO},
  booktitle = {Proceedings of the 2027 ACM/IEEE International Conference on Human-Robot Interaction (HRI '27)},
  year      = {2027}
}
```

## References

- Russell, J. A. (1980). A circumplex model of affect. *Journal of Personality and Social Psychology*, 39(6), 1161–1178.
- Searle, J. R. (1976). A classification of illocutionary acts. *Language in Society*, 5(1), 1–23.
- Searle, J. R., & Vanderveken, D. (1985). *Foundations of Illocutionary Logic*. Cambridge University Press.
- Zhang, H., Wang, X., Xu, H., Zhou, Q., Gao, K., Su, J., Zhao, J., Li, W., & Chen, Y. (2024). MIntRec2.0: A large-scale benchmark dataset for multimodal intent recognition and out-of-scope detection in conversations. In *The Twelfth International Conference on Learning Representations (ICLR)*. https://openreview.net/forum?id=nY9nITZQjc
