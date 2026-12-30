# Creates and configures GitHub repos and their GitLab replicas. See README.md.
#
# This repo is public, so the list of projects stays out of it: see projects.example.tfvars.

terraform {
  required_version = ">= 1.11" # write-only arguments, which keep tokens out of the state

  required_providers {
    github = {
      source  = "integrations/github"
      version = "~> 6.13"
    }
    gitlab = {
      source  = "gitlabhq/gitlab"
      version = "~> 19.7"
    }
  }

  backend "local" {} # repos.sh gives the path
}

variable "github_owner" {
  description = "GitHub account that owns the repos. repos.sh stops if gh uses another one."
  type        = string
}

variable "github_status_token" {
  description = "Fine-grained GitHub token with \"Commit statuses: write\", for the projects with status_token = true."
  type        = string
  ephemeral   = true
  default     = null
}

variable "projects" {
  description = "One entry per project. The key is the repo name, on GitHub and on GitLab."
  type = map(object({
    description    = string
    import_github  = optional(bool, false) # the GitHub repo already exists
    import_gitlab  = optional(string)      # path of the GitLab project, if it already exists
    gitlab_name    = optional(string)      # display name on GitLab, if it differs from the repo name
    github_wiki    = optional(bool, false)
    pages_domain   = optional(string)
    runner_ids     = optional(set(number), []) # self-hosted runners to enable
    status_token   = optional(bool, false)     # store GITHUB_STATUS_TOKEN on GitLab
    status_version = optional(number, 1)       # raise it to send a new token
  }))
}

provider "github" {
  owner = var.github_owner
}

provider "gitlab" {}

# --- GitHub ---

import {
  for_each = { for name, p in var.projects : name => p if p.import_github }
  to       = github_repository.this[each.key]
  id       = each.key
}

resource "github_repository" "this" {
  for_each = var.projects

  name               = each.key
  description        = each.value.description
  visibility         = "private"
  has_issues         = true
  has_projects       = true
  has_wiki           = each.value.github_wiki
  archive_on_destroy = true

  lifecycle {
    prevent_destroy = true
  }
}

# --- GitLab: a replica of GitHub that runs the CI and serves Pages ---

import {
  for_each = { for name, p in var.projects : name => p.import_gitlab if p.import_gitlab != null }
  to       = gitlab_project.this[each.key]
  id       = each.value
}

resource "gitlab_project" "this" {
  for_each = var.projects

  name                   = coalesce(each.value.gitlab_name, each.key)
  path                   = each.key
  description            = each.value.description
  visibility_level       = "private"
  initialize_with_readme = false    # the first replicated push must land in an empty project
  pages_access_level     = "public" # otherwise the site of a private project asks for a login
  archive_on_destroy     = true

  lifecycle {
    prevent_destroy = true
  }
}

resource "gitlab_project_runner_enablement" "this" {
  for_each = merge([
    for name, p in var.projects : { for id in p.runner_ids : "${name}/${id}" => { name = name, id = id } }
  ]...)

  project   = gitlab_project.this[each.value.name].id
  runner_id = each.value.id
}

resource "gitlab_project_variable" "github_status_token" {
  for_each = { for name, p in var.projects : name => p if p.status_token }

  project          = gitlab_project.this[each.key].id
  key              = "GITHUB_STATUS_TOKEN"
  value_wo         = var.github_status_token
  value_wo_version = tostring(each.value.status_version)
  masked           = true
  hidden           = true
  protected        = false # GitLab hides protected variables from ordinary branches
}

resource "gitlab_pages_domain" "this" {
  for_each = { for name, p in var.projects : name => p.pages_domain if p.pages_domain != null }

  project          = gitlab_project.this[each.key].id
  domain           = each.value
  auto_ssl_enabled = true
}

# --- Outputs ---

output "projects" {
  description = "Projects whose GitHub repo needs the GITLAB_MIRROR_TOKEN secret, read by repos.sh."
  value       = sort(keys(var.projects))
}

output "pages_dns" {
  description = "DNS records to create by hand for each Pages domain."
  # The code only proves who owns the domain, and it is published in the DNS anyway.
  value = {
    for name, d in gitlab_pages_domain.this : d.domain => {
      cname = "${d.domain} CNAME <GitLab user>.gitlab.io"
      txt   = "_gitlab-pages-verification-code.${d.domain} TXT gitlab-pages-verification-code=${nonsensitive(d.verification_code)}"
    }
  }
}
