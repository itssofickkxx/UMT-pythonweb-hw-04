import argparse
import asyncio
import logging
from pathlib import Path

import aiofiles
from aiopath import AsyncPath


logging.basicConfig(
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filename="errors.log"
)


async def copy_file(file_path: AsyncPath, output_folder: AsyncPath):
    try:
        extension = file_path.suffix.lower()

        if not extension:
            extension = "no_extension"
        else:
            extension = extension[1:]

        destination_folder = output_folder / extension

        await destination_folder.mkdir(
            parents=True,
            exist_ok=True
        )

        destination_file = destination_folder / file_path.name

        async with aiofiles.open(file_path, "rb") as src:
            content = await src.read()

        async with aiofiles.open(destination_file, "wb") as dst:
            await dst.write(content)

    except Exception as error:
        logging.error(
            f"Помилка копіювання {file_path}: {error}"
        )


async def read_folder(source_folder: AsyncPath,
                      output_folder: AsyncPath):

    tasks = []

    try:
        async for item in source_folder.iterdir():

            if await item.is_dir():
                tasks.append(
                    read_folder(item, output_folder)
                )

            elif await item.is_file():
                tasks.append(
                    copy_file(item, output_folder)
                )

        await asyncio.gather(*tasks)

    except Exception as error:
        logging.error(
            f"Помилка читання папки {source_folder}: {error}"
        )


async def main():
    parser = argparse.ArgumentParser(
        description="Асинхронне сортування файлів"
    )

    parser.add_argument(
        "source",
        help="Шлях до вихідної папки"
    )

    parser.add_argument(
        "output",
        help="Шлях до папки призначення"
    )

    args = parser.parse_args()

    source_folder = AsyncPath(args.source)
    output_folder = AsyncPath(args.output)

    if not await source_folder.exists():
        print("Вихідна папка не існує")
        return

    await output_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    await read_folder(
        source_folder,
        output_folder
    )


if __name__ == "__main__":
    asyncio.run(main())