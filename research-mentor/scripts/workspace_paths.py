"""Project-relative paths and Windows directory junctions (including Python 3.11)."""
import ntpath
import stat
from pathlib import PureWindowsPath


def is_junction(info):
    return getattr(info, "st_reparse_tag", None) == getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", 0xA0000003)


def linked_directory(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(info.st_mode) or is_junction(info)


def project_relative(path):
    # is_absolute() alone accepts drive-relative C:file and rooted \file on Windows.
    if path.anchor:
        return False
    if isinstance(path, PureWindowsPath):
        if any(":" in part or (part not in (".", "..") and part.endswith((" ", ".")))
               for part in path.parts):
            return False
        if hasattr(ntpath, "isreserved"):
            return not ntpath.isreserved(path)
        return not path.is_reserved()
    return True


def internal_path(relative):
    names = {".git", ".research-mentor"}
    if isinstance(relative, PureWindowsPath):
        return any(part.casefold() in names for part in relative.parts)
    return bool(names.intersection(relative.parts))
