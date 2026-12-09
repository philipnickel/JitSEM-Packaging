"""Build only what jitsem-stack lacks; take the rest from the channel.

Asks `pixi publish --dry-run` for the file each package would become on this platform. A package
whose file is already on the channel is not built: it stops being published, and the manifests
stop naming its source (path or workspace entries), so the recipes that ask for it by name get
the published one from the channel. CI only: the edits are made to the checkout and never
committed. Prints the packages left to build and, in Actions, sets the step output `build`.
"""

import os
import pathlib
import re
import subprocess
import sys
import urllib.error
import urllib.request

CHANNEL = "https://prefix.dev/philipnickel/jitsem-stack"
ROOT = pathlib.Path(__file__).resolve().parents[2]


def planned():
    """(name, version, build string, platform) of every package `pixi publish` would build."""
    out = subprocess.run(
        ["pixi", "publish", "--dry-run", "--target-dir", "output", "--color", "never"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    )
    text = out.stdout + out.stderr
    found = re.findall(r"^\s*- (\S+) v(\S+) \[(\S+)\] \((\S+)\)", text, re.M)
    if not found:
        sys.exit("pixi publish --dry-run listed no packages:\n" + text)
    return found


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def on_channel(name, version, build, platform):
    """prefix.dev answers a file it holds with a redirect to its storage, and one it lacks with 404."""
    url = f"{CHANNEL}/{platform}/{name}-{version}-{build}.conda"
    opener = urllib.request.build_opener(NoRedirect)
    try:
        with opener.open(urllib.request.Request(url, method="HEAD"), timeout=60) as response:
            return response.status == 200
    except urllib.error.HTTPError as error:
        if error.code in (301, 302, 303, 307, 308):
            return True
        if error.code == 404:
            return False
        raise


def use_published(name):
    source_ref = re.compile(rf'^{re.escape(name)} = \{{ (path = "[^"]*"|workspace = true) \}}\n', re.M)
    for manifest in [ROOT / "pixi.toml", *sorted(ROOT.glob("recipes/*/pixi.toml"))]:
        text = manifest.read_text()
        if manifest.parent.name == name and manifest.parent.parent.name == "recipes":
            text = text.replace("publish = true", "publish = false")
        text = source_ref.sub("", text)
        manifest.write_text(text)


def main():
    left = []
    for name, version, build, platform in planned():
        if on_channel(name, version, build, platform):
            print(f"on the channel, not built: {name}-{version}-{build} ({platform})")
            use_published(name)
        else:
            left.append(name)
    print("to build: " + (" ".join(left) if left else "nothing"))
    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        with open(github_output, "a") as out:
            out.write(f"build={'true' if left else 'false'}\n")


if __name__ == "__main__":
    main()
