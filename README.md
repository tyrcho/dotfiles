Michel's dotfiles: shell, git, editor and coding agent config, for several machines. This repo is public. Work config lives in a separate private repo, installed on top of this one.

## Usage

```bash
git clone https://github.com/tyrcho/dotfiles ~/dotfiles
~/dotfiles/install.sh --dry-run perso                 # preview
~/dotfiles/install.sh perso                           # personal machine
~/dotfiles/install.sh --overlay ~/dotfiles-work       # work machine
```

The script needs `jq`. It is safe to run again, and should be after files were added or moved. Replaced files go to `~/.dotfiles-backup/`. For a new Mac, follow [`docs/Mac Setup.md`](docs/Mac%20Setup.md).

**Where a file goes:** in `common/`, unless it names a tool, an account or a machine that belongs to one context only. Anything about work goes in the work repo.

**Branches:** `main` is the only permanent branch, and every machine follows it. A change is a short branch and a PR to `main`. A branch never stands for a machine.

**Checks:** `scripts/check-public.sh` looks for work content and secrets, `tests/install-test.sh` runs the installer in temporary home folders. GitHub runs both on each PR.

## Implementation details / Architecture

Each layer mirrors the home folder: `common/.vimrc` is linked to `~/.vimrc`.

| Folder | Content |
| --- | --- |
| `common/` | every machine |
| `macos/` | every Mac, plus the Brewfile and app preferences |
| `perso/` | personal machines |
| `tools/` | standalone scripts |

The work repo uses the same layout (`common/`, `macos/`, `linux/`). Layers combine this way:

- **Links:** file by file, except the Neovim config and each skill, which are linked as folders. Two layers that give the same file are an error.
- **Local files:** a layer's `local-files` lists paths, one per line, that stay local on that machine because other tools write into them. Its `post-install.sh` can make them load the shared version.
- **zsh:** `~/.zshrc` stays local and loads `~/.config/zsh/*.zsh` in name order. A file named `05-*.zsh` can set `extra_plugins` for oh-my-zsh.
- **git:** shared settings are in `~/.config/git/config`. `~/.gitconfig` stays local, holds the email, and wins.
- **ssh:** `~/.ssh/config` stays local and includes `~/.ssh/config.d/*.conf`.
- **Claude Code:** `~/.claude/settings.json` is merged from every layer. Change the layer files, since the next run replaces the merged file (after a backup). Rules of all layers sit together in `~/.claude/rules/`.
- **Neovim:** a layer can give extra Python paths in `~/.config/nvim-local/pyright_paths.lua`.
