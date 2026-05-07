import json
from pathlib import Path


def save_json(
    path: str,
    data: dict,
):

    file_path = Path(path)

    file_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(file_path, "w") as f:
        json.dump(
            data,
            f,
            indent=2,
        )


def save_markdown(
    path: str,
    content: str,
):

    file_path = Path(path)

    file_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(file_path, "w") as f:
        f.write(content)
