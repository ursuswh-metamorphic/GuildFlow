# ContractNLI · what counts as evidence for a clause

Koreeda and Manning, *ContractNLI: A Dataset for Document-level Natural Language Inference for Contracts*, supplied EMNLP Findings 2021 pp.1907–1919, inventory N. [Stanford dataset](https://stanfordnlp.github.io/contract-nli/) links the [model](https://github.com/stanfordnlp/contract-nli-bert). Kept separate from the six GuildFlow research streams.

## Reconstruction

Sections 1–2, Fig.1 and Tables 1–2. Seventeen fixed hypotheses × 607 NDAs drawn from EDGAR and PDF sources, segmented at sentences or list items. Labels entailment, contradiction, not mentioned. Evidence is a set of spans rather than one answer interval. Appendix A.1 pp.1917–18 describes worker input and different coverage review by split, including fuller primary review on much of test. Avoid assuming equivalent noise. Table 10 lists hypotheses. 86% of documents exceed 512 tokens. This is a restricted NDA reading benchmark, not general contractual interpretation.

    h, document → span boundaries → dynamic overlapping contexts
    insert markers, concatenate with h, encode each context
    score marker membership and CLS relation
    train with span loss + λ times class loss, mask missing evidence contexts
    average span probabilities across covering windows
    aggregate relation probabilities using evidence-weighted windows

Figure 4 and Algorithm 1 p.1910, losses and aggregation p.1911. Dynamic starts preserve whole spans and surrounding tokens where feasible. Cost grows with hypotheses and windows, with quadratic attention in context length. No per-example remote inference is intrinsic. dataset/encoder.py convert_example_to_features handles available space and doc_stride. model/identification_classification/bert.py forward uses two-class span logits and cross entropy (binary equivalent with a logit difference), optional ignore versus not_mentioned strategy. postprocess.py compute_predictions_logits supports weighted or unweighted aggregation and optional calibration. evaluation.py precision_at_recall scans thresholds. Settings matter. A code option alone does not establish the selected paper run.

## Results and limitations

Sections 4–5, pp.1911–14, Tables 3–9. Ten hyperparameter configurations with top three selected on development NLI accuracy versus 18 for SQuAD. Appendix Table 11 includes batch 32, 3–5 epochs, context 64/128, λ 0.05–0.4, weighted on/off. Table 4 BERT-large reports .922 evidence mAP, .793 precision at 80% recall, .875 accuracy, .357 contradiction F1, .834 entailment F1. Evidence selection can look strong beside weak contradiction recognition. Gold evidence and exception analyses in Tables 6–7 isolate related difficulties. A high accuracy majority predictor exploits hypothesis priors. Test is not an unseen-hypothesis split.

Recount from ZIP JSON, 423/61/123 documents, 17 hypotheses each. Reimplemented Table 4 oracle per-hypothesis majority using test label counts and reproduced .6738403 → .674. It deliberately observes test labels, inappropriate for deployment. Training-majority on test gives .6594931. The CUDA 11.1.1/Python 3.8.5 setup with torch 1.7.1 and transformers 4.5.1 was not installed. No fitted transformer score reproduced.

## GuildFlow retrieval experiment

The v4 diagnostic uses only development examples with annotated evidence (519 entailments and 95 contradictions). Rank exact presegmented spans by cosine of raw term counts, then change only the weight to smoothed document-local inverse span frequency. Lowercase ASCII terms, source-order tie-breaks. At k=3 full set recovery increases from 115 to 148 of 614 at the same 1842 span reads. At k=8, 273/614 full and 482/614 any, requiring 4912 reads. For contradiction, only 39/95 full at k=8. This is our retrieval experiment, not the published TF-IDF baseline. Repeated hypotheses and documents make the 614 observations dependent. Missing evidence is not proof of exclusion. No retriever promoted. Require independent tests of exceptions, supersession and jointly binding clauses before applying NLI to GuildFlow.
