"""Stage the nine English translation packs for Project: STEMularity.

Run with no argument to use languages/stage/translate/models, or pass the
destination directory directly, e.g. python fetch_packs.py site/translate/models.
The pinned files come from Mozilla's Firefox Remote Settings attachments.
"""
import argparse
import hashlib
import http.client
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, build_opener

HERE = Path(__file__).resolve().parent
ORIGIN = "https://firefox-settings-attachments.cdn.mozilla.net/"
LANGUAGES = {"es", "fr", "pt", "zh", "zh-Hant", "ja", "ar", "ko", "he"}
PATH = re.compile(r"main-workspace/translations-models/[a-f0-9-]{36,100}\.(?:bin|spm)")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def pins():
    data = json.loads((HERE / "packs.json").read_bytes())
    if set(data) != LANGUAGES:
        raise ValueError("Unexpected language list")
    files = {}
    for lang, pack in data.items():
        if set(pack) not in ({"model", "lex", "vocab"}, {"model", "lex", "srcvocab", "trgvocab"}):
            raise ValueError(f"Invalid pack structure for {lang}")
        for role, (path, size, digest) in pack.items():
            if (not PATH.fullmatch(path) or not re.fullmatch("[0-9a-f]{64}", digest)
                    or type(size) is not int or not 0 < size <= 64 * 1024 * 1024):
                raise ValueError(f"Invalid pin for {lang} {role}")
            if digest in files and files[digest][2] != size:
                raise ValueError("Conflicting pinned lengths")
            files[digest] = (f"{lang} {role}", path, size, digest)
    return list(files.values())


def verify_file(path, size, digest):
    if (path.is_symlink() or not path.is_file() or path.stat().st_size != size
            or hashlib.sha256(path.read_bytes()).hexdigest() != digest):
        raise ValueError(f"Unverified file at {path}. Existing files are never replaced.")


def download(path, size, digest):
    opener = build_opener(NoRedirect)
    for attempt in range(3):
        try:
            with opener.open(ORIGIN + path, timeout=90) as response:
                if response.status != 200 or response.geturl() != ORIGIN + path:
                    raise ValueError("Unexpected attachment response")
                if response.headers.get("Content-Length") not in (None, str(size)):
                    raise ValueError("Unexpected attachment size")
                data = response.read(size + 1)
        except HTTPError as error:
            error.close()
            if attempt == 2 or error.code not in (408, 429, 500, 502, 503, 504):
                raise
        except (URLError, TimeoutError, ConnectionError, http.client.IncompleteRead):
            if attempt == 2:
                raise
        else:
            if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"Attachment failed size or SHA-256 check for {digest}")
            return data
        time.sleep(2 ** attempt)


def stage(dest, spec):
    label, path, size, digest = spec
    target = dest / digest
    if target.exists() or target.is_symlink():
        verify_file(target, size, digest)
        return f"Reused {label} ({size:,} bytes)"
    data = download(path, size, digest)
    with target.open("xb") as out:
        out.write(data)
    verify_file(target, size, digest)
    return f"Saved {label} ({size:,} bytes)"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, nargs="?",
                        default=HERE / "stage" / "translate" / "models")
    dest = parser.parse_args().destination
    specs = pins()
    if dest.absolute() != dest.resolve():
        raise ValueError("Use a direct path for the model directory")
    dest.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(max_workers=2) as workers:
        for result in workers.map(lambda spec: stage(dest, spec), specs):
            print(result, flush=True)
    print(f"Verified {len(LANGUAGES)} packs, {len(specs)} files, "
          f"{sum(s[2] for s in specs):,} bytes in {dest}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, http.client.HTTPException) as exc:
        sys.exit(f"Could not stage translation models. {exc}")
