#!/usr/bin/python3
"""Publish static files from GitHub main without executing repository code."""

from pathlib import Path
import shutil
import subprocess
import tempfile


STATE = Path("/var/lib/supertoys")
REPOSITORY = STATE / "repository.git"
RELEASES = STATE / "releases"
CURRENT = STATE / "current"
REMOTE = "https://github.com/emotional-toys/website.git"
ROOT_FILES = {"ai.txt", "index.html", "llms.txt", "robots.txt", "sitemap.xml"}
PRIVATE_STORY_FILES = {
    "stories/henry/henry-aeonvoice.wav",
    "stories/henry/henry-supertoy-concept.png",
    "stories/star-mouse/star-mouse-night-illustration.png",
}
MEDIA_TYPES = {
    ".avif", ".css", ".gif", ".ico", ".jpeg", ".jpg", ".js", ".m4a", ".mp3",
    ".ogg", ".opus", ".png", ".svg", ".wav", ".webp", ".woff", ".woff2",
}


def git(*args, **kwargs):
    return subprocess.run(
        ["/usr/bin/git", f"--git-dir={REPOSITORY}", *args],
        check=True,
        **kwargs,
    )


def published_path(source):
    path = Path(source)
    if any(part.startswith(".") for part in path.parts):
        return None
    if source == "docs/SMTWAA-deck.pdf":
        return Path("pages/smtwaa/SMTWAA-deck.pdf")
    if source in ROOT_FILES:
        return path
    if path.parts[0] == "pages" and path.suffix.lower() in MEDIA_TYPES | {".html", ".pdf"}:
        return path
    if (
        path.parts[0] in {"assets", "stories"}
        and path.suffix.lower() in MEDIA_TYPES
        and source not in PRIVATE_STORY_FILES
    ):
        return path
    return None


def build_release(commit, release):
    entries = git("ls-tree", "-rz", "--full-tree", commit, stdout=subprocess.PIPE).stdout
    with tempfile.TemporaryDirectory(prefix=".build-", dir=RELEASES) as staging:
        public = Path(staging) / "public"
        public.mkdir(mode=0o755)
        for entry in entries.split(b"\0"):
            if not entry:
                continue
            metadata, name = entry.split(b"\t", 1)
            mode, _, object_id = metadata.decode("ascii").split()
            destination = published_path(name.decode("utf-8"))
            if destination is None:
                continue
            if mode not in {"100644", "100755"}:
                raise ValueError(f"Expected a regular file at {name!r}")
            target = public / destination
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as output:
                git("cat-file", "blob", object_id, stdout=output)

        index = public / "index.html"
        if not index.is_file() or not index.stat().st_size:
            raise ValueError("Release requires a nonempty index.html")
        public.rename(release)


def main():
    previous = CURRENT.resolve() if CURRENT.is_symlink() else None
    if previous is not None:
        remote_head = git(
            "ls-remote", "--exit-code", REMOTE, "refs/heads/main", stdout=subprocess.PIPE
        ).stdout.split()[0].decode("ascii")
        if previous == RELEASES / remote_head:
            return

    if not REPOSITORY.exists():
        git("init", "--bare", "--quiet")
    git("fetch", "--quiet", "--depth=1", "--no-tags", REMOTE, "refs/heads/main")
    commit = git("rev-parse", "--verify", "FETCH_HEAD^{commit}", stdout=subprocess.PIPE).stdout.decode().strip()
    RELEASES.mkdir(exist_ok=True)
    release = RELEASES / commit
    if previous == release:
        return
    if not release.exists():
        build_release(commit, release)

    with tempfile.TemporaryDirectory(prefix=".switch-", dir=STATE) as staging:
        link = Path(staging) / "current"
        link.symlink_to(release)
        link.replace(CURRENT)
    print(f"Published {commit}", flush=True)

    for old_release in RELEASES.iterdir():
        if old_release not in {release, previous} and old_release.is_dir():
            shutil.rmtree(old_release)


if __name__ == "__main__":
    main()
