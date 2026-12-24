# Proceedings Index

Find conference papers by title keywords and keep each DOI tied to its title. This Telegraph miner targets `ACADEMIC_SEARCH_GENERAL` for [Mission 18](https://github.com/telegraphprotocol/bounties/issues/268). It uses the node's native request and response mapping directly against the [Crossref REST API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/). No private proxy or API key is needed.

## Two-minute walkthrough

1. Install Python 3.10+ and run `python -m pip install PyYAML==6.0.3`.
2. Run `python -m unittest -v` to check URL encoding, missing fields, an empty page and papers that share a title.
3. Run `python verify.py "data race detection" "symbolic execution" "multi agent systems" "gkxzqvf989psewnotsuchtopic"`. Compare the output to [the recorded requests](examples.jsonl). Open each DOI at https://doi.org/ to check its title. Queries are sequential and anonymous. The last request is a negative control.
4. Inspect [the mapping](miner.yaml). The node sends title keywords as `query.title`, fixes the work type to `proceedings-article`, and requests only citation metadata. It maps the first title and DOI from each hit in the same order. `total_matches` is the search index's estimated hit count, not the size of the returned page.

## Why title search?

A broad bibliographic query for “data race detection” returned a food adulteration paper in a trial. With the title filter, the first five hits all concerned concurrency. The search is lexical. Use short, specific keywords. A result alone does not establish the paper's findings or publication quality. The index may have incomplete deposits and multiple works with the same title.

The recorded queries exercise the public upstream. The small Python verifier checks fields and URLs independently of Telegraph's natural-language parser. It rejects incomplete citation pairs. Network responses, search order and latency vary. The node may cache answers for 30 minutes. Respect Crossref's rate limits and back off on 429. No abstracts or full text are redistributed.

## Competition record

Season II Part 2, Track 1. The node's free MCP intent lookup identified the query and citation fields. At epoch 266 its ranking tool reported this intent unranked. See [MCP evidence](discovery.json). Each upstream request is free. A routed request carries the configured Telegraph testnet price.

Code and configuration are available under the MIT license.
