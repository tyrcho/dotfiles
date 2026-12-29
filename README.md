Michel's dotfiles: shell, git, editor and coding agent config, for several machines. This page is for Michel, for the coding agents that change these files, and for anyone who wants to copy an idea.

The config is split into two repos:

- **This repo** is public. It holds the installer and all the config that is not about work. A personal machine needs only this repo.
- **The work repo** is private. It holds only what names a work tool, account or repo. It has no installer: this repo's `install.sh` adds it on top with `--overlay`.

## Usage

```bash
git clone -b main https://github.com/tyrcho/dotfiles ~/dotfiles
~/dotfiles/install.sh --dry-run perso                 # preview
~/dotfiles/install.sh perso                           # personal machine
~/dotfiles/install.sh --overlay ~/dotfiles-work       # work machine
```

The script needs `jq`. It is safe to run again. Run it after adding or moving a file. Replaced files go to `~/.dotfiles-backup/`. For a new Mac, follow [`docs/Mac Setup.md`](docs/Mac%20Setup.md).

**Where a file goes:** in `common/`, unless it names a tool, an account or a machine that belongs to one context only. Anything about work goes in the work repo.

**Changes:** make a short branch and a PR to `main`, then delete the branch once it is merged. A branch never stands for a machine.

**Checks:** `scripts/check-public.sh` looks for work content and secrets, `tests/install-test.sh` runs the installer in temporary home folders. GitHub runs both on each PR.

## Implementation details / Architecture

### Branches

| Branch | Intent |
| --- | --- |
| `main` | The live config. Every machine follows it. |
| `personal-laptop` | Archive of the personal laptop's setup before the layers. Nothing new goes there. Delete it once that laptop runs `main` and nothing in it is missing from `main`. |
| `master` | Archive of the first dotfiles, from 2017 to 2020, where the home folder was the git checkout. It also holds the first version of `gitlab-to-github`, which now lives in `tools/`. GitHub still opens this branch by default, so clone with `-b main`. |

Any other branch is a change in progress and has an open PR.

### Folders

A layer is a folder that mirrors the home folder: `common/.vimrc` is linked to `~/.vimrc`. The installer picks the layers that fit the machine.

| Folder | Intent |
| --- | --- |
| `common/` | Layer for every machine: zsh, git, tmux, Vim, Neovim, and the rules, skills and hooks of the coding agents |
| `macos/` | Layer for every Mac. It also holds the Brewfile, the VS Code extension list and the iTerm2 and AltTab preferences, which are imported by hand |
| `perso/` | Layer for personal machines only, installed with `install.sh perso` |
| `docs/` | Setup steps for a new Mac |
| `scripts/` | Helpers for this repo: the check for private content, and the merge rules for the Claude Code settings |
| `tests/` | Tests of the installer |
| `tools/` | Standalone tools that are not config. [`gitlab-to-github`](tools/gitlab-to-github/README.md) copies GitLab repos to GitHub |
| `.github/` | The workflow that runs the checks on each PR |

### How layers combine

The work repo has its own `common/`, `macos/` and `linux/` layers. All layers combine this way:

- **Links:** file by file, except the Neovim config and each skill, which are linked as folders. Two layers that give the same file are an error.
- **Local files:** a layer's `local-files` lists paths, one per line, that stay local on that machine because other tools write into them. Its `post-install.sh` can make them load the shared version.
- **zsh:** `~/.zshrc` stays local and loads `~/.config/zsh/*.zsh` in name order. A file named `05-*.zsh` can set `extra_plugins` for oh-my-zsh.
- **git:** shared settings are in `~/.config/git/config`. `~/.gitconfig` stays local, holds the email, and wins.
- **ssh:** `~/.ssh/config` stays local and includes `~/.ssh/config.d/*.conf`.
- **Claude Code:** `~/.claude/settings.json` is merged from every layer. Change the layer files, since the next run replaces the merged file (after a backup). Rules of all layers sit together in `~/.claude/rules/`. Claude Code loads that folder by itself, so `CLAUDE.md` links to the rules as an index and never imports them with `@`. Codex reads the same file but sees only the links.
- **Neovim:** a layer can give extra Python paths in `~/.config/nvim-local/pyright_paths.lua`.
