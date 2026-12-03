from collections.abc import Callable
from datetime import datetime as dt
from enum import IntEnum
from pathlib import Path
from typing import Literal, overload


class PathTarget(IntEnum):
    FILE = 0
    DIRECTORY = 1


@overload
def pathValidator(
    *, optional: Literal[False] = False, missing_ok: bool = False, target: PathTarget | None = None
) -> Callable[[str], Path]: ...


@overload
def pathValidator(
    *, optional: Literal[True], missing_ok: bool = False, target: PathTarget | None = None
) -> Callable[[str | None], Path | None]: ...


def pathValidator(
    *, optional: bool = False, missing_ok: bool = False, target: PathTarget | None = None
) -> Callable[[str], Path] | Callable[[str | None], Path | None]:
    # If path target is not None, then existence check is implied in the pathlib methods.
    # This might conflict with intentional existence check skip.
    if missing_ok and target is not None:
        raise RuntimeError("Using path target and skipping existence check are mutually exclusive options")

    def validate(in_path: str) -> Path:
        path: Path = Path(in_path)
        if target is not None:
            match target:
                case PathTarget.FILE:
                    if not path.is_file():
                        raise ValueError(f"Path '{path}' is not a file")
                    return path
                case PathTarget.DIRECTORY:
                    if not path.is_dir():
                        raise ValueError(f"Path '{path}' is not a directory")
                    return path
                case _:
                    raise RuntimeError(f"Unexpected path type '{target}'")
        if not missing_ok and not path.exists():
            raise RuntimeError(f"Path '{path}' does not exist")
        return path

    if not optional:
        return validate

    def validateOptional(in_path: str | None) -> Path | None:
        if in_path is None:
            return None
        return validate(in_path)

    return validateOptional


@overload
def datetimeValidator(dt_format: str, *, optional: Literal[False] = False) -> Callable[[str], dt]: ...


@overload
def datetimeValidator(dt_format: str, *, optional: Literal[True]) -> Callable[[str | None], dt | None]: ...


def datetimeValidator(
    dt_format: str, *, optional: bool = False
) -> Callable[[str], dt] | Callable[[str | None], dt | None]:
    def validate(ts: str) -> dt:
        return dt.strptime(ts, dt_format)

    if not optional:
        return validate

    def validateOptional(ts: str | None) -> dt | None:
        if ts is None:
            return None
        return validate(ts)

    return validateOptional
