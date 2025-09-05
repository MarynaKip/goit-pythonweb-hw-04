import argparse
import asyncio
import logging
from pathlib import Path
import shutil

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)


async def copy_file(src: Path, dst_folder: Path) -> None:
    """
    Асинхронно копіює файл у підпапку призначення на основі його розширення.
    """
    try:
        ext = src.suffix.lower()[1:] or "no_extension"
        target_dir = dst_folder / ext
        target_dir.mkdir(parents=True, exist_ok=True)

        dst = target_dir / src.name

        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, shutil.copy2, src, dst)

        logging.info(f"Copied {src} -> {dst}")
    except Exception as e:
        logging.error(f"Error copying {src}: {e}")


async def read_folder(src_folder: Path, dst_folder: Path) -> None:
    """
    Рекурсивно обходить усі файли у вихідній папці та копіює їх у цільову.
    """
    tasks = []
    for file_path in src_folder.rglob("*"):
        if file_path.is_file():
            tasks.append(copy_file(file_path, dst_folder))

    await asyncio.gather(*tasks)


def main():
    parser = argparse.ArgumentParser(description="Асинхронне сортування файлів за розширенням.")
    parser.add_argument("source", type=str, help="Шлях до вихідної папки")
    parser.add_argument("output", type=str, help="Шлях до цільової папки")

    args = parser.parse_args()

    src_folder = Path(args.source).resolve()
    dst_folder = Path(args.output).resolve()

    if not src_folder.exists():
        logging.error(f"Source folder {src_folder} does not exist")
        return

    asyncio.run(read_folder(src_folder, dst_folder))


if __name__ == "__main__":
    main()
