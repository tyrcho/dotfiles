.PHONY: help test approve
.DEFAULT_GOAL := help

help: ## Afficher la liste des cibles
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

test: ## Passer les exemples au contrôle des mots et comparer au résultat approuvé
	@$(MAKE) -s word-check-output | diff -u tests/word_check.approved.txt - && echo "word check: OK"

approve: ## Approuver le nouveau résultat après avoir relu les différences
	@$(MAKE) -s word-check-output > tests/word_check.approved.txt

word-check-output:
	@for f in tests/samples/*.md; do echo "== $$f"; ../writing-review/scripts/word_check.py --lang fr "$$f" || true; done
