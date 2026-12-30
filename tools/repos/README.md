# repos

## Usage

This tool creates and configures GitHub repos and their GitLab replicas with Terraform. One private file lists the projects.

### Set up a machine

1. Install `gh`, `jq` and Terraform 1.11 or later, then run `gh auth login`.
2. Copy the example list, then edit it. Set `github_owner` to your GitHub login:

   ```bash
   mkdir -p ~/.config/repos
   cp projects.example.tfvars ~/.config/repos/projects.tfvars
   ```

3. Store the tokens in the macOS keychain. The value is prompted, not shown:

   ```bash
   security add-generic-password -U -a "$USER" -s GITLAB_TOKEN -w
   security add-generic-password -U -a "$USER" -s GITLAB_MIRROR_TOKEN -w
   security add-generic-password -U -a "$USER" -s GITHUB_STATUS_TOKEN -w   # optional
   ```

| Token | Rights | Used for |
| --- | --- | --- |
| `GITLAB_TOKEN` | GitLab, scope `api` | Terraform only |
| `GITLAB_MIRROR_TOKEN` | GitLab, scope `write_repository`, plus `read_api` if a workflow reads pipelines | Stored in each GitHub repo as a secret with the same name, for the workflow that replicates to GitLab |
| `GITHUB_STATUS_TOKEN` | GitHub fine-grained token, "Commit statuses: write" | Shows the GitLab pipeline result on pull requests, for projects with `status_token = true` |

Create these tokens by hand: GitLab.com keeps [project access tokens](https://docs.gitlab.com/user/project/settings/project_access_tokens/) for paid plans. A variable set in the environment wins over the keychain, so other systems can use the tool too.

### Create or change a project

```bash
make plan      # read it: nothing should be destroyed
make apply
make secrets   # after a new project or a new GITLAB_MIRROR_TOKEN
```

`.terraform.lock.hcl` pins the providers. To update them, run `terraform init -upgrade`, then commit the file.

### Project options

| Option | Effect |
| --- | --- |
| `description` | Required. Shown on GitHub and GitLab |
| `import_github = true` | The GitHub repo exists: manage it instead of creating it |
| `import_gitlab = "me/my-app"` | The GitLab project exists: manage it instead of creating it |
| `gitlab_name = "My App"` | Display name on GitLab. By default, the repo name |
| `github_wiki = true` | Turns on the GitHub wiki |
| `pages_domain = "my-app.example.com"` | Domain of the GitLab Pages site. `make apply` prints the DNS records to create by hand |
| `runner_ids = [12345]` | Self-hosted GitLab runners to enable |
| `status_token = true` | Stores `GITHUB_STATUS_TOKEN` on GitLab |
| `status_version = 2` | Raise it to send a new `GITHUB_STATUS_TOKEN` |

Importing a repo also applies the settings of `main.tf` to it, so read the plan first. For example, the repo becomes private.

### Test

`make test` uses fake providers and a fake `gh`, so it needs no account.

## Implementation details / Architecture

- **GitHub is the source, GitLab is a replica** that runs the pipelines and serves the site. Both are private, but the Pages site is public. The replication workflow belongs to each project: this tool gives it only its token.
- **The tool stops if `gh` uses another account than `github_owner`**, so a machine with a work and a personal login never changes the wrong one.
- **The list of projects stays out of this repo**, which is public.
- **The state is in `~/.local/state/repos/`**, on one machine only. It holds no token. If it is lost, set `import_github` and `import_gitlab` for each project and apply again.
- **`gh` stores the replication token, not Terraform**, because [the GitHub provider writes secrets to the state in clear text](https://github.com/integrations/terraform-provider-github/blob/v6.13.0/docs/resources/actions_secret.md). The GitLab variable uses a write-only argument, which stays out of the state.
- **Nothing gets deleted by mistake:** if you remove a project from the list, Terraform stops with an error (`prevent_destroy`).
