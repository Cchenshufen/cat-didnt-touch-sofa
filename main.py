"""Publish the original photograph at the path required by make.fun."""

from pathlib import Path
from tempfile import TemporaryDirectory

MAX_IMAGE_BYTES = 1 << 20  # The contest accepts files up to 1 MiB.


def read_photo(photo: Path) -> bytes:
    """Reject oversized or visibly truncated input before touching the output."""
    with photo.open("rb") as stream:
        image = stream.read(MAX_IMAGE_BYTES + 1)  # One extra byte detects overflow.
    if len(image) > MAX_IMAGE_BYTES:
        raise ValueError("entry.jpg exceeds the 1 MiB limit")
    if not image.startswith(b"\xff\xd8\xff") or not image.endswith(b"\xff\xd9"):
        raise ValueError("entry.jpg is missing a JPEG boundary marker")
    return image


def publish_entry(photo: Path, target: Path) -> None:
    image = read_photo(photo)  # Keep the original JPEG encoding.
    target.parent.mkdir(parents=True, exist_ok=True)
    # Stage on the same filesystem so the final replacement is atomic.
    with TemporaryDirectory(dir=target.parent) as scratch:
        staged = Path(scratch) / target.name
        staged.write_bytes(image)
        staged.replace(target)


if __name__ == "__main__":
    source = Path(__file__).resolve().with_name("entry.jpg")
    publish_entry(source, Path("/output/entry.png"))
