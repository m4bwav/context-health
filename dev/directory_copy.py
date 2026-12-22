"""Build directory/, the Markdown and JSON copy of a plugin, and say when it is behind. dev/build_directory.py calls this with
what differs between repositories.

A plugin directory takes only Markdown, text, JSON, YAML and raster images from a publisher that it has not verified. Scripts,
tests and the like stay in the full repository, and a link to one of them points there.

Home: https://github.com/m4bwav/unity-agent, with tests/test_directory_copy.py. chartwright, context-health, everscout,
readwright, threewright and wikiwright ship the same file, byte for byte: change it at home, then copy it.
"""
import json
import re
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "directory"
TEXT = {".md", ".txt", ".json", ".yaml", ".yml"}
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
SKIP = {"agents.md", "claude.md", "claude.local.md"}
TOP = ("README.md", "LICENSE")
# The record of the upkeep. A copy that is behind in these alone passes --check: a research note need not wait for a rebuild.
UPKEEP = {"changelog.md", "evals.json", "evergreen.json", "learnings.md", "learnings-archive.md", "research.md", "tests.md"}
LINK = re.compile(r"\]\((?![a-z]+:|#)([^)\s#]+)")


class Copy:
    """note: what stands above the README. trees: the folders that are copied. skip: more file names to leave out."""

    def __init__(self, note, description, trees=("skills",), skip=(), branch="main"):
        self.note, self.trees, self.branch = note, [ROOT / t for t in trees], branch
        self.skip = SKIP | {s.lower() for s in skip}
        self.meta = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        self.meta["description"] = description
        for key in ("hooks", "mcpServers", "commands"):  # they run scripts that this copy leaves out
            self.meta.pop(key, None)

    def ships(self, path):
        """Is this file or folder of the repository in the copy, at the same place?"""
        if path.is_dir():
            return any(t == path or t in path.parents for t in self.trees)
        return path in [ROOT / t for t in TOP] or (path.suffix.lower() in TEXT | IMAGES and path.name.lower() not in self.skip
                                                   and any(t in path.parents for t in self.trees))

    def links(self, text, folder):
        """Point each link to something that this copy leaves out at the full repository. A link to nothing stays as it is."""
        def fix(m):
            target = (folder / m[1]).resolve()
            if not target.exists() or ROOT not in target.parents or self.ships(target):
                return m[0]
            kind = "tree" if target.is_dir() else "raw" if target.suffix.lower() in IMAGES else "blob"
            return "](%s/%s/%s/%s" % (self.meta["repository"].rstrip("/"), kind, self.branch, target.relative_to(ROOT).as_posix())
        return LINK.sub(fix, text)

    def put(self, source, target):
        data = source.read_bytes()
        if len(data) > 250_000:
            raise SystemExit("too big for the directory: %s" % source)
        if data[:2] == b"#!":
            raise SystemExit("a script (the directory refuses it): %s" % source)
        if source.suffix.lower() in TEXT:
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError as e:
                raise SystemExit("not UTF-8 (the directory refuses it): %s: %s" % (source, e))
            if "\0" in text:
                raise SystemExit("NUL byte (the directory refuses it): %s" % source)
            if source.suffix.lower() == ".md":
                data = self.links(text, source.parent).encode("utf-8")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    def build(self, out):
        made = 0
        for tree in self.trees:
            for f in sorted(tree.rglob("*")):
                if f.is_file() and self.ships(f):
                    self.put(f, out / f.relative_to(ROOT))
                    made += 1
        (out / ".claude-plugin").mkdir(parents=True)
        (out / ".claude-plugin/plugin.json").write_bytes((json.dumps(self.meta, indent=2) + "\n").encode("utf-8"))
        shutil.copy2(ROOT / ".claude-plugin/icon.png", out / ".claude-plugin/icon.png")
        shutil.copy2(ROOT / "LICENSE", out / "LICENSE")
        readme = (ROOT / "README.md").read_bytes().decode("utf-8")
        (out / "README.md").write_bytes((self.note + self.links(readme, ROOT)).encode("utf-8"))
        total = sum(1 for p in out.rglob("*") if p.is_file())
        if total > 512:
            raise SystemExit("%d files, over the 512 limit" % total)
        return "directory/: %d files (%d from %s)" % (total, made, ", ".join(t.name for t in self.trees))

    def behind(self):
        """The files of directory/ that a rebuild would change, add or remove."""
        with tempfile.TemporaryDirectory() as tmp:
            self.build(Path(tmp) / "directory")
            want, have = contents(Path(tmp) / "directory"), contents(OUT)
        return sorted(f for f in want.keys() | have.keys() if want.get(f) != have.get(f))

    def main(self, args):
        """--check: name each file that is behind; exit 1 when one of them is more than a record of the upkeep. Otherwise build."""
        if args == ["--check"]:
            late = self.behind()
            for f in late:
                print("directory/%s is behind; run python dev/build_directory.py" % f)
            return int(any(Path(f).name.lower() not in UPKEEP for f in late))
        if args:
            raise SystemExit("usage: python dev/build_directory.py [--check]")
        if OUT.exists():
            shutil.rmtree(OUT)
        print(self.build(OUT))
        return 0


def contents(folder):
    """Every file by its relative path. Line ends are made equal: a checkout may change them."""
    return {p.relative_to(folder).as_posix(): p.read_bytes().replace(b"\r\n", b"\n") for p in folder.rglob("*") if p.is_file()}
