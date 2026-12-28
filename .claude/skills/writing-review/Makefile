.PHONY: help test approve
.DEFAULT_GOAL := help

help: ## Show this list of targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

test: ## Run the word check on the samples and diff against the approved output
	@$(MAKE) -s word-check-output | diff -u tests/word_check.approved.txt - && echo "word check: OK"

approve: ## Re-approve the word check output after reviewing the diff
	@$(MAKE) -s word-check-output > tests/word_check.approved.txt

word-check-output:
	@for f in tests/samples/*.md; do echo "== $$f"; scripts/word_check.py "$$f" || true; done
