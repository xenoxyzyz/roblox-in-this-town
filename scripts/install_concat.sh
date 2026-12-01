#!/usr/bin/env bash
set -euo pipefail

# Pinned to the tested official Concat release; update version and digests together.
version="0.2.13"
case "$(uname -m)" in
  x86_64|amd64)
    asset="Concat-${version}-linux-x86_64.deb"
    sha256="bf5204f000cdfa2a389a1c28a3c70ad4a1482b439280f36e5621ac319578dc87"
    ;;
  aarch64|arm64)
    asset="Concat-${version}-linux-aarch64.deb"
    sha256="2bae3289d694a1e4dfab3d9f96b20d985d5a33b6b261ec0712dc55c8e8d8bee9"
    ;;
  *)
    echo "Unsupported Linux architecture: $(uname -m)" >&2
    exit 1
    ;;
esac

for tool in curl sha256sum dpkg-deb; do
  command -v "$tool" >/dev/null 2>&1 || { echo "Required command not found: $tool" >&2; exit 1; }
done
if ! command -v apt >/dev/null 2>&1; then
  echo "This installer requires Debian/Ubuntu with apt. See https://github.com/jub0t/Concat/releases for other Linux packages." >&2
  exit 1
fi

tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT
package="$tmpdir/$asset"
url="https://github.com/jub0t/Concat/releases/download/v${version}/${asset}"
echo "Downloading Concat ${version} from the official GitHub release…"
curl -fL --retry 2 "$url" -o "$package"
printf '%s  %s\n' "$sha256" "$package" | sha256sum -c -
dpkg-deb --info "$package" >/dev/null

if [[ "$EUID" -eq 0 ]]; then
  apt install -y "$package"
else
  command -v sudo >/dev/null 2>&1 || { echo "Install requires root or sudo." >&2; exit 1; }
  sudo apt install -y "$package"
fi

concat --version
echo "Concat is ready. The assembler uses: concat --mcp headless"
