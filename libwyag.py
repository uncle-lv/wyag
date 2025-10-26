import argparse
import sys

from gitrepository import repo_create, repo_find, GitRepository
from gitobject import object_read, object_find, object_hash


argparser = argparse.ArgumentParser(description="The stupidest content tracker")
argsubparsers = argparser.add_subparsers(title="Commands", dest="command")
argsubparsers.required = True

argsp = argsubparsers.add_parser("init", help="Initialize a new, empty repository.")
argsp.add_argument(
    "path",
    metavar="directory",
    nargs="?",
    default=".",
    help="Where to create the repository.",
    type=str,
)

argsp = argsubparsers.add_parser(
    "cat-file", help="Provide content of repository objects"
)
argsp.add_argument(
    "type",
    metavar="type",
    choices=["blob", "commit", "tag", "tree"],
    help="Specify the type",
    type=str,
)
argsp.add_argument("object", metavar="object", help="The object to display", type=str)

argsp = argsubparsers.add_parser(
    "hash-object", help="Compute object ID and optionally creates a blob from a file"
)
argsp.add_argument(
    "-t",
    metavar="type",
    dest="type",
    choices=["blob", "commit", "tag", "tree"],
    default="blob",
    help="Specify the type",
    type=str,
)
argsp.add_argument(
    "-w",
    dest="write",
    action="store_true",
    help="Actually write the object into the database",
)
argsp.add_argument("path", help="Read object from <file>", type=str)


def cat_file(repo: GitRepository, obj: str, fmt: bytes | None = None) -> None:
    object = object_read(repo, object_find(repo, obj, fmt=fmt))
    if not object:
        raise Exception("No such a object file.")

    sys.stdout.buffer.write(object.serialize())


def cmd_init(args: argparse.Namespace):
    repo_create(args.path)


def cmd_cat_file(args: argparse.Namespace) -> None:
    repo = repo_find()
    if not repo:
        raise Exception("No git directory.")

    cat_file(repo, args.object, fmt=args.type.encode())


def cmd_hash_object(args: argparse.Namespace):
    if args.write:
        repo = repo_find()
    else:
        repo = None

    with open(args.path, "rb") as fd:
        sha = object_hash(fd, args.type.encode(), repo)
        print(sha)


def main(argv: list[str] = sys.argv[1:]):
    args = argparser.parse_args(argv)
    match args.command:
        case "cat-file":
            cmd_cat_file(args)
        case "hash-object":
            cmd_hash_object(args)
        case "init":
            cmd_init(args)
        case _:
            print("Bad command.")
