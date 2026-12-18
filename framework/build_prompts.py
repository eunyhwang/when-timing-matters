import csv
import json
from datetime import date
import numpy as np
import pandas as pd
from config import MASTER_MERGED, OUT_DIR, TEMPORAL_COLS, SPATIAL_COLS

DESCRIPTIONS_FILE = 'feature_descriptions.txt'
SCENARIOS_FILE    = 'scenarios.json'

SYSTEM_PROMPT = ("You are a social robot interacting with a human. "
                 "Based on the dialogue, generate a SHORT response (1-2 sentences). "
                 "Please try to understand what's the humans intention by their last utterance, not only what they say.")
BEHAVIOUR_HEADER = "Observed the human's nonverbal behaviour during their last utterance:"
#PRESENTATIONS = ['relative']
PRESENTATIONS = ['plain', 'relative']

def load_descriptions(path):
    """Read 'feature_name: description' lines; skip blank lines and '#' comments."""
    descriptions = {}
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            name, text = line.split(':', 1)
            descriptions[name.strip()] = text.strip()
    return descriptions


class PromptBuilder:
    def __init__(self, descriptions):
        self.descriptions = descriptions
        self.profiles = None        # {intent: {'temporal': {...}, 'snapshot': {...}}}
        self.pair_features = None   # {pair: {'intents': [a, b], 'group': .., 'features': [...]}}
        self.meta = {'created': date.today().isoformat()}

    def build_profiles(self, data_path):
        df = pd.read_csv(data_path)
        missing = [c for c in TEMPORAL_COLS + SPATIAL_COLS if c not in df.columns]
        if missing:
            raise ValueError(f"Features missing from data: {missing}")
        medians = df.groupby('Label')[TEMPORAL_COLS + SPATIAL_COLS].median()

        def clean(row, cols):
            return {c: (None if pd.isna(row[c]) else float(row[c])) for c in cols}

        self.profiles = {intent: {'temporal': clean(row, TEMPORAL_COLS),
                                  'snapshot': clean(row, SPATIAL_COLS)}
                         for intent, row in medians.iterrows()}
        self.meta['profiles'] = {
            'source': str(data_path), 'statistic': 'median',
            'n_utterances': {k: int(v) for k, v in df.groupby('Label').size().items()},
        }
        return self

    def build_pair_features(self, pairing_paths):
        pairing = pd.concat([pd.read_csv(p) for p in pairing_paths])
        self.pair_features = {}
        for pair, g in pairing.groupby('pair'):
            a, b = [s.strip() for s in pair.split(' vs ')]
            sig = g[g['sig']].sort_values('effect_r', key=abs, ascending=False)
            self.pair_features[pair] = {'intents': [a, b],
                                        'group': str(g['group'].iloc[0]),
                                        'features': sig['feature'].tolist()}
        self.meta['pair_features'] = {
            'source': [str(p) for p in pairing_paths],
            'criterion': 'Mann-Whitney U, Bonferroni alpha = 0.05/72 (column "sig"); '
                         'ordered by |effect_r|',
        }
        missing = {f for info in self.pair_features.values() for f in info['features']
                   if f not in self.descriptions}
        if missing:
            raise ValueError(f"No description for: {sorted(missing)}")
        return self

    def features_for(self, intent):
        for info in self.pair_features.values():
            if intent in info['intents']:
                return info['features']
        raise KeyError(f"No pair found for intent '{intent}'")

    def relative_position(self, intent, feature, value):
        """Share of the other intents whose typical value is below this intent's value."""
        others = [p['temporal'][feature] for k, p in self.profiles.items()
                  if k != intent and p['temporal'][feature] is not None]
        if value is None or len(others) < 2:
            return None
        return round(100 * np.mean(np.array(others) < value))

    def behaviour_lines(self, intent, presentation):
        lines = []
        for f in self.features_for(intent):
            value = self.profiles[intent]['temporal'][f]
            if value is None:
                continue
            line = f"- {self.descriptions[f]}: {value:.3f}"
            if presentation == 'relative':
                pct = self.relative_position(intent, f, value)
                if pct is not None:
                    line += f" (higher than {pct}% of other communicative intents' typical values)"
            lines.append(line)
        return lines

    def build_prompt(self, condition, dialogue, intent=None, presentation='plain'):
        """
        condition    : 'ON' or 'OFF'
        dialogue     : list of [speaker, text], key utterance last
        intent       : ON only; used to look up the profile, never shown to the LLM
        presentation : ON only; 'plain' (description + value) or 'relative' (+ position)
        Returns (system_prompt, user_prompt, features_used)
        """
        user = "Dialogue:\n" + "\n".join(f"{s}: {t}" for s, t in dialogue)
        features = []
        if condition == 'ON':
            features = self.features_for(intent)
            user += "\n\n" + BEHAVIOUR_HEADER + "\n" + "\n".join(
                self.behaviour_lines(intent, presentation))
        elif condition != 'OFF':
            raise ValueError("condition must be 'ON' or 'OFF'")
        #user += "\n\n" + CLOSING
        return SYSTEM_PROMPT, user, features

    def build_all(self, scenarios):
        records = []
        for scen_id, scen in scenarios.items():
            if scen_id.startswith('_'):
                continue
            system, user, used = self.build_prompt('OFF', scen['dialogue'])
            records.append({'prompt_id': f"{scen_id}_OFF", 'scenario': scen_id,
                            'intent': None, 'condition': 'OFF', 'presentation': None,
                            'features': used, 'system': system, 'user': user})
            for intent in scen['intents']:
                for presentation in PRESENTATIONS:
                    system, user, used = self.build_prompt('ON', scen['dialogue'],
                                                           intent, presentation)
                    records.append({'prompt_id': f"{scen_id}_{intent}_ON_{presentation}",
                                    'scenario': scen_id, 'intent': intent,
                                    'condition': 'ON', 'presentation': presentation,
                                    'features': used, 'system': system, 'user': user})
        return records

    def save(self, records, out_dir):
        with open(out_dir / 'intent_profiles.json', 'w') as f:
            json.dump({'_meta': self.meta['profiles'], **self.profiles}, f, indent=2)
        with open(out_dir / 'pair_features.json', 'w') as f:
            json.dump({'_meta': self.meta['pair_features'], **self.pair_features}, f, indent=2)
        with open(out_dir / 'prompts.jsonl', 'w') as f:
            f.write(json.dumps({'_meta': self.meta}) + "\n")
            for r in records:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        # Copy-paste version: system + user combined into one plain-text block per prompt
        with open(out_dir / 'prompts.txt', 'w', encoding='utf-8') as f:
            for r in records:
                f.write(f"===== {r['prompt_id']} =====\n{r['system']}\n\n{r['user']}\n\n\n")
        with open(out_dir / 'responses_template.csv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(['prompt_id', 'scenario', 'intent', 'condition', 'presentation',
                        'model', 'model_version', 'temperature', 'date', 'response'])
            for r in records:
                w.writerow([r['prompt_id'], r['scenario'], r['intent'], r['condition'],
                            r['presentation'], '', '', '', '', ''])


if __name__ == '__main__':
    with open(SCENARIOS_FILE, encoding='utf-8') as f:
        scenarios = json.load(f)

    builder = (PromptBuilder(load_descriptions(DESCRIPTIONS_FILE))
               .build_profiles(MASTER_MERGED)
               .build_pair_features([OUT_DIR / 'pairing_g1.csv', OUT_DIR / 'pairing_g2.csv']))
    records = builder.build_all(scenarios)
    builder.save(records, OUT_DIR)