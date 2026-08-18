# Structured Demand-Signal Extraction from Unstructured Text

Comparing rule-based and LLM-based methods for pulling structured demand
signals (entity, event type, direction, magnitude, evidence) out of short
news snippets and product reviews. MPCS 53113 mini project.

The two LLM methods (zero-shot and few-shot) are both pure prompting against
an existing model, GPT-5.6 Sol, via manual batched prompts run through the
ChatGPT web UI (see "LLM methods" below for why it's manual rather than API
calls). Separately, the DistilBERT extension (`src/finetune_distilbert.py`)
fine-tunes a model on the dataset; see "Additional analyses" below.

## Repo layout

```
data/
  build_dataset.py              (~340 lines) hand-authored dataset builder.
                                 Every example's text and label was written/
                                 verified by hand; run it to regenerate
                                 dataset.jsonl.
  dataset.jsonl                  101 labeled examples, one JSON record per
                                 line: {id, category, text, label}.
                                 category is one of real / synthetic /
                                 adversarial.
  labeling_guidelines.md         the annotation rules applied while labeling.
  build_paraphrases.py          (~150 lines) additional analysis: builds 2 hand-
                                 written paraphrases each for 20 base
                                 examples, same gold label, different
                                 wording -- data/paraphrase_dataset.jsonl.
  paraphrase_dataset.jsonl       60 rows (20 groups x [original, 2
                                 paraphrases]) for the robustness test.

src/
  schema.py                      (~55 lines) the shared record schema +
                                 validator.
  rule_based.py                   (~150 lines) keyword/regex extraction
                                 method (unrestricted entity vocabulary).
  rule_based_restricted.py        (~35 lines) variant using a fixed
                                 12-entity lexicon instead of generic regex
                                 for entity extraction; see "Entity
                                 restriction analysis" below.
  sentiment_baseline.py           (~55 lines) VADER-based direction-only
                                 baseline.
  llm_extractor.py                 (~150 lines) the prompt design (schema
                                 description + few-shot examples), defined
                                 once and shared by every LLM-facing script
                                 below -- both the manual-batching path used
                                 for this project's results and a direct
                                 API-calling path (Anthropic by default,
                                 swappable) that lets the same prompt run
                                 unmodified against a provider's API if a
                                 key is available. See "LLM methods" below.
  build_llm_prompts.py             (~85 lines) builds batched prompts
                                 (~17-20 examples/batch) for manually
                                 running zero-shot/few-shot extraction
                                 through a chat UI -- writes llm_prompts/.
  parse_llm_responses.py           (~110 lines) parses the manually-pasted
                                 replies from llm_responses/ into
                                 results/predictions_{zero_shot,few_shot}.jsonl.
  run_extraction.py                (~90 lines) runs rule_based/sentiment
                                 (no manual step needed) over dataset.jsonl,
                                 writes results/predictions_*.jsonl. Can also
                                 run the LLM methods directly against the
                                 Anthropic API if ANTHROPIC_API_KEY is set
                                 (alternative path, not what was used here).
  evaluate.py                      (~200 lines) computes per-field P/R/F1,
                                 exact match, valid-JSON rate, evidence-
                                 grounding accuracy; writes
                                 results/metrics.json + metrics.md.
  error_analysis.py                (~110 lines) buckets each method's
                                 mistakes (negation missed, implicit signal
                                 missed, hallucinated magnitude, entity
                                 confusion, sarcasm misread) and writes
                                 results/error_analysis.md.
  entity_restriction_analysis.py   (~120 lines) feedback follow-up:
                                 compares unrestricted vs. lexicon-
                                 restricted rule-based entity accuracy,
                                 split by in-/out-of-lexicon examples --
                                 writes results/entity_restriction_analysis.md.
  build_paraphrase_llm_prompts.py  (~45 lines) same batching idea as
                                 build_llm_prompts.py, for
                                 paraphrase_dataset.jsonl -- writes
                                 llm_prompts_paraphrase/.
  parse_paraphrase_llm_responses.py (~65 lines) parses
                                 llm_responses_paraphrase/ into
                                 results/paraphrase_predictions_*.jsonl.
  run_paraphrase_extraction.py     (~55 lines) runs rule_based/sentiment
                                 over paraphrase_dataset.jsonl.
  paraphrase_consistency.py        (~130 lines) measures
                                 whether each method gives the same
                                 prediction across a base example and its
                                 paraphrases -- results/paraphrase_robustness.md.
  newsvendor_case_study.py         (~150 lines) toy newsvendor
                                 inventory model showing how extraction
                                 errors translate to excess expected
                                 inventory cost -- results/newsvendor_case_study.md.
  finetune_distilbert.py           (~185 lines) the only place
                                 in this project any model is trained:
                                 fine-tunes distilbert-base-uncased with a
                                 3-head classifier (event_type/direction/
                                 magnitude) on an 81/20 train/val split of
                                 the dataset, on CPU. Writes
                                 results/distilbert_predictions.jsonl (val
                                 set only) and
                                 results/distilbert_training_log.json
                                 (per-epoch train/val loss).
  evaluate_distilbert.py           (~90 lines) scores DistilBERT against the
                                 other 4 methods on the SAME held-out
                                 20-example val subset (an apples-to-apples
                                 comparison distinct from metrics.md, which
                                 uses the full 101) -- writes
                                 results/distilbert_comparison.md.

results/                          generated by the scripts above (not hand-edited).
report/                           the written report (see report/report.md).
llm_prompts/, llm_responses/               manual batch round-trip for the main dataset.
llm_prompts_paraphrase/, llm_responses_paraphrase/   same, for the paraphrase set.
requirements.txt
```

## Setup

```
pip install -r requirements.txt
```

`rule_based`, `sentiment`, and all the analysis/case-study scripts need no
API key at all. See below for how the LLM methods were actually run.

## LLM methods: manual batching through ChatGPT, not the API

`llm_extractor.py` defines the prompt logic (schema description + few-shot
examples) once, so it can be sent to a model either by direct API call or by
hand through a chat UI without changing the prompt itself. For this
project, the available LLM access was a ChatGPT Plus web subscription,
which does not include API credits. Rather than provision a
separate paid API key just for this project, the zero-shot and few-shot
methods were run through the model available: GPT-5.6 Sol via
ChatGPT. The same prompts `llm_extractor.py` would send to an API are
grouped into batches of ~17-20 examples by `build_llm_prompts.py`, pasted by
hand into ChatGPT one batch at a time, and the replies saved and parsed back
by `parse_llm_responses.py` into the exact same prediction format
`run_extraction.py` would produce from a direct API call -- so
`evaluate.py`/`error_analysis.py` don't know or care which path generated
the predictions. All "LLM"/"zero-shot"/"few-shot" results in this project
were produced by GPT-5.6 Sol.

```
python src/build_llm_prompts.py                # writes llm_prompts/*.txt
# paste each file into ChatGPT, save the reply to llm_responses/<same filename>
python src/parse_llm_responses.py               # writes results/predictions_{zero_shot,few_shot}.jsonl
```

## Running the pipeline

```
python data/build_dataset.py                    # regenerate data/dataset.jsonl (optional, already committed)
python src/run_extraction.py --methods rule_based sentiment   # the two methods that need no manual step
# + the manual LLM batch round-trip above
python src/evaluate.py                           # writes results/metrics.json + metrics.md
python src/error_analysis.py                     # writes results/error_analysis.md
python src/entity_restriction_analysis.py        # writes results/entity_restriction_analysis.md
```

Additional analyses (paraphrase robustness + newsvendor case study + DistilBERT fine-tuning):

```
python data/build_paraphrases.py
python src/run_paraphrase_extraction.py
python src/build_paraphrase_llm_prompts.py       # + manual ChatGPT round-trip, same pattern as above
python src/parse_paraphrase_llm_responses.py
python src/paraphrase_consistency.py             # writes results/paraphrase_robustness.md
python src/newsvendor_case_study.py              # writes results/newsvendor_case_study.md (reuses existing predictions, no new LLM calls)
python src/finetune_distilbert.py                # trains on CPU, a few minutes; writes results/distilbert_predictions.jsonl + distilbert_training_log.json
python src/evaluate_distilbert.py                # writes results/distilbert_comparison.md
```

## Dataset

101 examples: 66 real-style (news headline / review), 25 synthetic
controlled, 10 adversarial (negation, sarcasm, indirect wording, no-signal
text). See `data/labeling_guidelines.md` for the annotation rules. The
dataset was authored directly in Python (not generated by an LLM), which
also guarantees every `evidence_span` in the ground truth is a real,
verified substring of its source text.

## Metrics

- Per-field macro precision/recall/F1 for `event_type`, `direction`, `magnitude`
- Whole-record exact match (entity + event_type + direction + magnitude all correct)
- Valid JSON rate (LLM methods)
- Evidence-grounding accuracy: among correctly-labeled examples, what
  fraction of returned `evidence_span` values are a real substring of the
  input text (catches "right answer, made-up reason")
- Entity-restriction accuracy split (in-lexicon vs. out-of-lexicon)
- Paraphrase group-consistency + accuracy-on-paraphrases
- Newsvendor excess expected cost per method
