from pathlib import Path

from .settings import REQUIRED_STICKERS


def ensure_stickers(stickers_dir: Path) -> None:
    """Проверяет наличие PNG-стикеров в assets/stickers/."""
    stickers_dir.mkdir(parents=True, exist_ok=True)
    missing = [name for name in REQUIRED_STICKERS if not (stickers_dir / f"{name}.png").exists()]
    if missing:
        raise FileNotFoundError(
            "Не найдены стикеры: "
            + ", ".join(f"{name}.png" for name in missing)
            + f". Положите файлы в {stickers_dir}"
        )
