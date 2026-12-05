from __future__ import annotations

import stat
import zipfile
from pathlib import Path, PurePosixPath


MAX_FILE_BYTES = 512 * 1024
MAX_ZIP_BYTES = 100 * 1024 * 1024
MAX_ZIP_ENTRIES = 30_000
IGNORE_DIRS = {".git", "node_modules", "__pycache__", "__macosx", ".venv", ".idea"}


class InputError(ValueError):
    pass


def parts_of(name: str) -> tuple[str, ...]:
    parts = name.split("/")
    if (
        not name or "\\" in name or ":" in name
        or any(not part or part in {".", ".."} for part in parts)
        or any(ord(c) < 32 for c in name)
    ):
        raise InputError("不支持的仓库内路径。")
    return tuple(parts)


def excluded(parts: tuple[str, ...]) -> bool:
    return any(
        part.casefold() in IGNORE_DIRS
        or part.casefold().startswith((".env", ".secret"))
        or part.casefold().endswith((".pem", ".key", ".pfx", ".p12"))
        for part in parts
    )


class Repo:
    """Access only named files. Archives are read in place, never extracted."""

    def __init__(self, source: Path):
        self.path = source.expanduser().resolve()
        self.archive = None
        self.entries: dict[str, zipfile.ZipInfo] = {}
        self.dirs: set[str] = set()
        self.root_names: set[str] = set()
        if self.path.is_dir():
            self.root_names = {p.name for p in self.path.iterdir()}
            return
        if not self.path.is_file() or self.path.suffix.lower() != ".zip":
            raise InputError("请选择本地仓库目录或 ZIP 文件。")
        if self.path.stat().st_size > MAX_ZIP_BYTES:
            raise InputError("ZIP 超过 100 MiB，请先移除不需要的产物。")
        try:
            self.archive = zipfile.ZipFile(self.path)
            self._index()
        except BaseException:
            self.close()
            raise

    def _index(self) -> None:
        rows = self.archive.infolist()
        if len(rows) > MAX_ZIP_ENTRIES:
            raise InputError("ZIP 文件数量超过上限。")
        indexed: list[tuple[tuple[str, ...], zipfile.ZipInfo]] = []
        for entry in rows:
            name = entry.orig_filename
            parts = parts_of(name.removesuffix("/") if entry.is_dir() else name)
            if excluded(parts) or parts[-1] == ".DS_Store":
                continue
            if stat.S_ISLNK(entry.external_attr >> 16):
                raise InputError("ZIP 包含符号链接，不能作为仓库输入。")
            indexed.append((parts, entry))
        if not indexed:
            raise InputError("ZIP 没有可用的仓库文件。")
        wrapped = (
            len({parts[0] for parts, _ in indexed}) == 1
            and all(len(parts) > 1 or entry.is_dir() for parts, entry in indexed)
        )
        for parts, entry in indexed:
            rel = parts[1:] if wrapped else parts
            if not rel:
                continue
            name = "/".join(rel)
            if not entry.is_dir():
                if name in self.entries:
                    raise InputError("ZIP 有同名文件，请重新打包。")
                self.entries[name] = entry
            for i in range(1, len(rel) + entry.is_dir()):
                self.dirs.add("/".join(rel[:i]))
        if not self.entries:
            raise InputError("ZIP 没有可用的仓库文件。")
        self.root_names = {name for name in self.entries if "/" not in name}

    def local_path(self, name: str) -> Path | None:
        parts = parts_of(name)
        if excluded(parts):
            return None
        cur = self.path
        for part in parts:
            cur = cur / part
            if cur.is_symlink():
                return None
        return cur

    def exists(self, name: str) -> bool:
        try:
            parts = parts_of(name)
        except InputError:
            return False
        if excluded(parts):
            return False
        if self.archive is not None:
            return name in self.entries or name in self.dirs
        p = self.local_path(name)
        return p is not None and (p.is_dir() or p.is_file())

    def read(self, name: str, limit: int = MAX_FILE_BYTES) -> str | None:
        data = self.read_bytes(name, limit)
        if data is None:
            return None
        try:
            return data.decode("utf-8")
        except UnicodeError as e:
            raise InputError(f"{name} 不是 UTF-8 文本。") from e

    def read_bytes(self, name: str, limit: int) -> bytes | None:
        parts = parts_of(name)
        if excluded(parts):
            return None
        if self.archive is not None:
            entry = self.entries.get(name)
            if entry is None:
                return None
            if entry.file_size > limit:
                raise InputError(f"{name} 超出单文件读取上限。")
            with self.archive.open(entry) as stream:
                data = stream.read(limit + 1)
        else:
            p = self.local_path(name)
            if p is None or not p.is_file():
                return None
            if p.stat().st_size > limit:
                raise InputError(f"{name} 超出单文件读取上限。")
            with p.open("rb") as stream:
                data = stream.read(limit + 1)
        if len(data) > limit:
            raise InputError(f"{name} 超出单文件读取上限。")
        return data

    def root_file(self, names: tuple[str, ...]) -> str | None:
        for name in names:
            if name in self.root_names and self.readable_file(name):
                return name
        folded = {name.casefold() for name in names}
        for name in sorted(self.root_names):
            if name.casefold() in folded and self.readable_file(name):
                return name
        return None

    def readable_file(self, name: str) -> bool:
        if self.archive is not None:
            return name in self.entries and not excluded(PurePosixPath(name).parts)
        p = self.local_path(name)
        return p is not None and p.is_file()

    def close(self) -> None:
        if self.archive is not None:
            self.archive.close()

    def __enter__(self) -> Repo:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
