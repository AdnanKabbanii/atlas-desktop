#!/usr/bin/env bash
# Run deliberately from the clean release folder, never from a personal Atlas profile.
set -euo pipefail
cd "$(dirname "$0")"
for tool in gh git dpkg-deb; do command -v "$tool" >/dev/null || { echo "Missing $tool"; exit 1; }; done
owner=$(gh api user --jq .login)
repo="$owner/atlas-desktop"
tag=v0.8.1-beta.1
echo "This creates https://github.com/$repo as a PUBLIC GPL-3.0-only project and publishes $tag."
echo "Only publish if you have rights to share this source and artwork."
if [[ ${1:-} != --dry-run ]]; then
  read -r -p "Type the repository name $repo to publish: " confirm
  [[ "$confirm" == "$repo" ]] || exit 1
fi
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
files=(.github/workflows/desktop.yml .gitignore LICENSE OFL.txt README.md main.py sidebar.py settings.py atlas_nebula.py smoke.py build.py package-linux.sh publish.sh requirements.txt atlas-beta.desktop atlas.png Inter_400Regular.ttf Inter_400Regular_Italic.ttf Inter_700Bold.ttf Inter_700Bold_Italic.ttf)
for f in "${files[@]}"; do
  [[ -f "$f" && ! -L "$f" ]] || exit 1
  mkdir -p "$stage/$(dirname "$f")"
  cp "$f" "$stage/$f"
done
cd "$stage"
bash package-linux.sh
git init -q -b main
git config user.name "$owner"
git config user.email "$(gh api user --jq .id)+$owner@users.noreply.github.com"
git add -- "${files[@]}"
git commit -qm "Atlas Desktop 0.8.1 beta 1"
git ls-files
if [[ ${1:-} == --dry-run ]]; then exit 0; fi
gh repo create "$repo" --public --source=. --remote=origin --description "Independent desktop client for WhatsApp Web"
git remote set-url origin "https://github.com/$repo.git"
git -c credential.helper= -c credential.helper="!gh auth git-credential" push -u origin main
gh release create "$tag" dist/*.deb --repo "$repo" --target main --prerelease --title "Atlas Desktop 0.8.1 beta 1" --notes "Unofficial desktop preview. Linux package and source. Windows and macOS builds pending. See README for privacy, setup and known limitations. Use a separate test profile."
