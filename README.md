# Proceedings Index

Find conference papers and journal articles by citation or topic and keep each DOI tied to its title. This Telegraph miner targets `ACADEMIC_SEARCH_GENERAL` for [Mission 18](https://github.com/telegraphprotocol/bounties/issues/268). It uses the node's native request and response mapping directly against the [Crossref REST API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/). No private proxy or API key is needed.

## Two-minute walkthrough

1. Install Python 3.10+ and run `python -m pip install PyYAML==6.0.3`.
2. Run `python -m unittest -v` to check URL encoding, missing fields, an empty page and papers that share a title.
3. Run `python verify.py "data race detection" "symbolic execution" "LoRA gradient approximation" "gkxzqvf989psewnotsuchtopic" "Vaswani Attention is All You Need"`. Compare the output to [the recorded requests](examples-v2.jsonl). Open each DOI at https://doi.org/ to check its title. Queries are sequential and anonymous. The fourth request is an empty control. The last tests an ambiguous title.
4. Inspect [the mapping](miner.yaml). The node sends citation terms as `query.bibliographic`, filters for proceedings and journals, and requests only citation metadata. It maps the first title and DOI from each hit in the same order. `total_matches` is the search index's estimated hit count, not the size of the returned page.

## Matching a citation

The initial proceedings-only index answered five validation questions, but just one answer cleared the quality bar. Version 2 searches journal articles as well and keeps bibliographic clues. For “data race detection” the first hit in [the second run](examples-v2.jsonl) is a journal article excluded by [the first filter](examples.jsonl). The LoRA-GA search still returns the NeurIPS paper. Four positive queries yielded 20 title/DOI pairs. One empty control yielded none.

Relevance rank is not identification. The query “Vaswani Attention is All You Need” returned a correction in drug discovery first. Check the requested venue, authors and year against the DOI landing page, and abstain if nothing matches. The index can lack deposits, and publication metadata alone says little about a finding's validity.

The recorded queries exercise the public upstream. The small Python verifier checks fields and URLs independently of Telegraph's natural-language parser. It rejects incomplete citation pairs. Network responses, search order and latency vary. The node may cache answers for 30 minutes. Respect Crossref's rate limits and back off on 429. No abstracts or full text are redistributed.

## Competition record

Season II Part 2, Track 1. The node's free MCP intent lookup identified the query and citation fields. At epoch 266 its ranking tool reported this intent unranked. See [MCP evidence](discovery.json). Each upstream request is free. A routed request carries the configured Telegraph testnet price.

Code and configuration are available under the MIT license.
