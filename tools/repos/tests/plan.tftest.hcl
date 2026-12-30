# Run with: terraform init -backend=false && terraform test
# The providers are fake: nothing reaches GitHub or GitLab.
mock_provider "github" {}
mock_provider "gitlab" {
  mock_resource "gitlab_project" {
    defaults = { id = "42" }
  }
}

variables {
  github_owner        = "me"
  github_status_token = "fake-status-token"
  projects = {
    full = {
      description  = "Site with a domain"
      gitlab_name  = "Full Site"
      pages_domain = "full.example.com"
      runner_ids   = [7]
      status_token = true
    }
    bare = {
      description = "Code only"
    }
  }
}

run "creates_private_repos_with_a_public_site" {
  command = plan

  assert {
    condition     = alltrue([for r in github_repository.this : r.visibility == "private"])
    error_message = "every GitHub repo must be private"
  }
  assert {
    condition     = alltrue([for p in gitlab_project.this : p.visibility_level == "private" && p.pages_access_level == "public"])
    error_message = "every GitLab project must be private, with public Pages"
  }
}

run "options_apply_only_where_asked" {
  command = plan

  assert {
    condition     = gitlab_project.this["full"].name == "Full Site" && gitlab_project.this["full"].path == "full" && gitlab_project.this["bare"].name == "bare"
    error_message = "gitlab_name changes the display name only, and defaults to the repo name"
  }

  assert {
    condition     = keys(gitlab_pages_domain.this) == ["full"] && keys(gitlab_project_variable.github_status_token) == ["full"]
    error_message = "only the full project has a domain and a status token"
  }
  assert {
    condition     = gitlab_project_runner_enablement.this["full/7"].runner_id == 7 && length(gitlab_project_runner_enablement.this) == 1
    error_message = "only the full project enables runner 7"
  }
}
