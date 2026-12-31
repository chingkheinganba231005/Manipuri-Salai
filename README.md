# Manipuri Salai

Manipuri kinship (yek salai, sagei, yumnak) studied with graph theory, simulation and small neural networks, plus a lookup tool families can use.

- **[web/index.html](web/index.html)**: *Yek check*. Type two yumnaks and see every yek each is listed under, whether they share one, what the mother's side adds, and what to ask elders. It works offline, and nothing typed leaves the page.
- **[docs/FINDINGS.md](docs/FINDINGS.md)**: the findings, how sure each one is, and what did not work.
- **[docs/REEL_SCRIPT.md](docs/REEL_SCRIPT.md)**: script, shot list and caption for the Instagram reel.
- **[docs/REEL_SCRIPT_MANIPURI.md](docs/REEL_SCRIPT_MANIPURI.md)**: the same script in Meiteilon (Meetei Mayek). A draft, to be checked by a fluent speaker.

The tool is for information. It reads one book by surname. Sagei elders decide.

## Data

| File | Contents |
|---|---|
| `data/register_apoklon_raw.txt` | Transcription of the yek rolls and crossing lists in *Sagei Salai Apoklon* (2000). `?` marks an uncertain reading |
| `data/register_members.csv` | 837 entries: yek, entry number, yumnak, uncertain or not |
| `data/register_crossings.csv` | 210 yumnaks recorded as entering another yek |
| `data/spelling_aliases.csv` | Spelling variants mapped to the register's form |
| `results/*.json` | Output of each analysis. Marriage data is published only as yek-level totals |

## Run it

```bash
pip install -r requirements.txt
python src/build_register.py          # raw text -> CSV, checks counts against the book
python src/crossing_network.py        # network of crossings, direction test
python src/check_confounds.py         # is it only the book's order?
python src/test_tradition.py          # "three original salais" test
python src/simulate_rules.py          # marriage rules and cousin marriage
python src/ancestry.py                # generations until all seven yeks
python src/name_patterns.py           # surname endings by yek
python src/office_names.py            # stress test of the -lakpam result
python src/nn_salai_from_name.py      # can a network guess the yek? (barely)
node web/test.js                      # tests for the tool's lookup and rules
```

Three scripts need text that is not stored here:

- `src/extract_marriages.py <folder of .txt> <pairs.csv>`, then `src/marriage_network.py <pairs.csv>`. Do not commit the pairs file, since it lists surnames of real couples.
- `src/crosscheck_wikipedia.py <Luwang.wikitext>`
- `src/train_matcher.py <Luwang.wikitext> <parity.json>` retrains the spelling network. Then `src/build_web.py` rebuilds `web/data.js`.

## Corrections

If your family's yek differs from the register, the family is right. Pick your yek in the tool and it gives you a correction note to copy. Corrections go in `data/`, with who confirmed them if they agree to be named.
