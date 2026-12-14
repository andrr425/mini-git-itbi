import argparse

from .repository import init_repository
from .common import find_repo_root
from .index import add_file, remove_file
from .status import show_status


def main():
    parser = argparse.ArgumentParser(
        description="MiniGit - A simple version control system"
    )

    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("init")
    subparsers.add_parser("status")

    add_parser = subparsers.add_parser("add")
    add_parser.add_argument("file")

    rm_parser = subparsers.add_parser("rm")
    rm_parser.add_argument("file")

    args = parser.parse_args()

    if args.command == "init":
        init_repository()

    elif args.command == "add":
        repo_root = find_repo_root()

        if repo_root is None:
            print("Not a MiniGit repository.")
            return

        add_file(repo_root, args.file)

    elif args.command == "rm":
        repo_root = find_repo_root()

        if repo_root is None:
            print("Not a MiniGit repository.")
            return

        remove_file(repo_root, args.file)

    elif args.command == "status":
        repo_root = find_repo_root()

        if repo_root is None:
            print("Not a MiniGit repository.")
            return

        show_status(repo_root)

    else:
        parser.print_help()
