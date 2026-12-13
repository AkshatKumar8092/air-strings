import urllib.request
from pathlib import Path


def ensure_model(url: str) -> str:
    """Download a model once and return its local path."""
    path = Path(url.rsplit("/", 1)[-1])
    if not path.exists():
        partial = path.with_suffix(".part")
        urllib.request.urlretrieve(url, partial)
        partial.rename(path)
    return str(path)
