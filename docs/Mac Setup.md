# Mac setup

## 1. Base
- [ ] Install Homebrew, then `brew install jq`. Restore the SSH keys into `~/.ssh/` (chmod 600).
- [ ] Clone the repo and run `install.sh` as shown in the [README](../README.md).
- [ ] `git config --global user.email you@example.com`

## 2. Packages and shell
- [ ] `brew bundle --file ~/dotfiles/macos/Brewfile` (optional, large)
- [ ] Install oh-my-zsh, plus these plugins in `~/.oh-my-zsh/custom/plugins/`: `djui/alias-tips`, `Aloxaf/fzf-tab`, `reegnz/jq-zsh-plugin` (as `jq`), `zsh-users/zsh-autosuggestions`
- [ ] `git clone https://github.com/z-shell/F-Sy-H ~/F-Sy-H`

## 3. Apps
- [ ] iTerm2: quit iTerm, then `defaults import com.googlecode.iterm2 ~/dotfiles/macos/iterm2.plist`
- [ ] AltTab: `defaults import com.lwouis.alt-tab-macos ~/dotfiles/macos/alt-tab.plist`
- [ ] VS Code: `xargs -n1 code --install-extension < ~/dotfiles/macos/vscode-extensions.txt`
- [ ] Raycast: import the `.rayconfig` export (not stored in git).
- [ ] Obsidian: open the vaults. Their settings live in each vault.

## Switching a Mac from the old `personal-laptop` branch

The clone is already in `~/dotfiles`. The installer replaces the old links and keeps `~/.gitconfig.local`.

```bash
cd ~/dotfiles && git status          # commit or stash local changes first
git fetch && git switch main
./install.sh --dry-run perso
./install.sh perso
```
