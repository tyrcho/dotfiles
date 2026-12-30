.PHONY: help plan apply secrets test fmt
.DEFAULT_GOAL := help

help: ## Show this list
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

plan: ## Show what would change on GitHub and GitLab
	@./repos.sh plan

apply: ## Make the changes, after you confirm
	@./repos.sh apply

secrets: ## Store the GITLAB_MIRROR_TOKEN secret in each GitHub repo
	@./repos.sh secrets

test: ## Check the format, validate and run the tests, without any account
	terraform fmt -check -recursive
	terraform init -backend=false -input=false
	terraform validate
	terraform test
	tests/repos-test.sh

fmt: ## Format the Terraform files
	terraform fmt -recursive
