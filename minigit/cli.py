import argparse

from .repository import init_repository
from .common import find_repo_root
from .index import add_file, remove_file
from .status import show_status
from .commit_log import commit, log
from .branches import branch_cmd, switch_cmd


def main():
    parser = argparse.ArgumentParser(
        description="MiniGit - A simple version control system"
    )

    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("init")
    subparsers.add_parser("status")

    add_parser = subparsers.add_parser("add")
    add_parser.add_argument("file")

    commit_parser = subparsers.add_parser("commit")
    commit_parser.add_argument("-m", dest="message", required=True)

    subparsers.add_parser("log")

    branch_parser = subparsers.add_parser("branch")
    branch_parser.add_argument("name")

    switch_parser = subparsers.add_parser("switch")
    switch_parser.add_argument("name")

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

    elif args.command == "commit":
        repo_root = find_repo_root()

        if repo_root is None:
            print("Not a MiniGit repository.")
            return

        commit(repo_root, args.message)

    elif args.command == "log":
        repo_root = find_repo_root()

        if repo_root is None:
            print("Not a MiniGit repository.")
            return

        log(repo_root)

    elif args.command == "branch":
        repo_root = find_repo_root()

        if repo_root is None:
            print("Not a MiniGit repository.")
            return

        branch_cmd(repo_root, args.name)

    elif args.command == "switch":
        repo_root = find_repo_root()

        if repo_root is None:
            print("Not a MiniGit repository.")
            return

        switch_cmd(repo_root, args.name)

    else:
        parser.print_help()
