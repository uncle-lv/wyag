from abc import ABC, abstractmethod
import os
import zlib
import hashlib
import io

from gitrepository import GitRepository, repo_file


class GitObject(ABC):
    fmt = b""

    def __init__(self, data: bytes | None = None) -> None:
        if data is not None:
            self.deserialize(data)
        else:
            self.init()

    @abstractmethod
    def serialize(self, repo: GitRepository | None = None) -> bytes:
        pass

    @abstractmethod
    def deserialize(self, data: bytes) -> None:
        pass

    def init(self):
        pass


class GitBlob(GitObject):
    fmt = b"blob"

    blobdata: bytes

    def serialize(self, repo: GitRepository | None = None) -> bytes:
        return self.blobdata

    def deserialize(self, data: bytes) -> None:
        self.blobdata = data


def object_read(repo: GitRepository, sha: str) -> GitObject | None:
    """read a git object.

    Args:
        repo (GitRepository): the GitRepository object.
        sha (str): the git object SHA-1 hash.

    Returns:
        GitObject | None: return the GitObject object if the object file exists, return None if it doesn't exist.
    """
    path = repo_file(repo, "objects", sha[0:2], sha[2:])

    if not os.path.isfile(path):
        return None

    with open(path, "rb") as f:
        raw = zlib.decompress(f.read())

        fmt_endidx = raw.find(b" ")
        fmt = raw[0:fmt_endidx]

        datalen_startidx = raw.find(b"\x00", fmt_endidx)
        datalen = int(raw[fmt_endidx:datalen_startidx].decode("ascii"))
        if datalen != len(raw) - datalen_startidx - 1:
            raise Exception(f"Malformed object {sha}: bad length")

        match fmt:
            case b"blob":
                c = GitBlob
            case _:
                raise Exception(f"Unknown type {fmt.decode('ascii')} for object {sha}")

        return c(raw[datalen_startidx + 1 :])


def object_write(obj: GitObject, repo: GitRepository | None = None) -> str:
    """write a git object to file and return its SHA-1 hash.

    Args:
        obj (GitObject): the GitObject object.
        repo (GitRepository | None, optional): the GitRepository object. Defaults to None.

    Returns:
        str: the SHA-1 hash of git object
    """
    data = obj.serialize()
    result = obj.fmt + b" " + str(len(data)).encode() + b"\x00" + data
    sha = hashlib.sha1(result).hexdigest()

    if repo:
        path = repo_file(repo, "objects", sha[0:2], sha[2:], mkdir=True)

        if not os.path.exists(path):
            with open(path, "wb") as f:
                f.write(zlib.compress(result))

    return sha


def object_find(
    repo: GitRepository, name: str, fmt: bytes | None = None, follow: bool = True
) -> str:
    return name


def object_hash(
    fd: io.BufferedReader, fmt: bytes, repo: GitRepository | None = None
) -> str:
    """Covert a file to a GitObject object and write it to file.

    Args:
        fd (io.BufferedReader): the file
        fmt (bytes): the git object format type
        repo (GitRepository | None, optional): the GitRepository object. Defaults to None.

    Returns:
        str: the SHA-1 hash of the file
    """
    data = fd.read()

    match fmt:
        case b"blob":
            obj = GitBlob(data)
        case _:
            raise Exception(f"Unknow type {fmt}!")

    return object_write(obj, repo)
