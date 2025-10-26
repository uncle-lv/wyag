import configparser
import os


class GitRepository:
    worktree: str  # the git repository path
    gitdir: str  # the .git path
    connf: configparser.ConfigParser  # the config parser

    def __init__(self, path: str, force: bool = False) -> None:
        """init a git repository

        Args:
            path (str): the repository's path
            force (bool, optional): disable all checks. Defaults to False.
        """
        self.worktree = path
        self.gitdir = os.path.join(path, ".git")

        if not (force or os.path.isdir(self.gitdir)):
            raise Exception(f"Not a git repository {path}")

        self.conf = configparser.ConfigParser()
        cf = repo_file(self, "config")

        if cf and os.path.exists(cf):
            self.conf.read([cf])
        elif not force:
            raise Exception("Configuration file missiong")

        if not force:
            vers = int(self.conf.get("core", "repositoryformatversion"))
            if vers != 0:
                raise Exception(f"Unsupported repositoryformatversion: {vers}")


def repo_path(repo: GitRepository, *path: str) -> str:
    """return the files/drectories path in .git

    Args:
        repo (GitRepository): the git repository

    Returns:
        str: the file/directory path
    """
    return os.path.join(repo.gitdir, *path)


def repo_file(repo: GitRepository, *path: str, mkdir: bool = False) -> str:
    """get the path of files in .git

    Args:
        repo (GitRepository): the git repository
        mkdir (bool, optional): create the parent directory automatically. Defaults to False.

    Returns:
        str | None: return the file path if file exists, return empty str if file doesn't exist.
    """
    if repo_dir(repo, *path[:-1], mkdir=mkdir):
        return repo_path(repo, *path)

    return ""


def repo_dir(repo: GitRepository, *path: str, mkdir: bool = False) -> str:
    """get the file path of subdirectories of .git

    Args:
        repo (GitRepository): the git repository
        mkdir (bool, optional): create the directory automatically. Defaults to False.

    Returns:
        str | None: return the direcotry path if directory exists, return empty str if directory doesn't exist.
    """
    repopath = repo_path(repo, *path)

    if os.path.exists(repopath):
        if os.path.isdir(repopath):
            return repopath
        else:
            raise Exception(f"Not a directory {repopath}")

    if mkdir:
        os.makedirs(repopath)
        return repopath
    else:
        return ""


def repo_default_config() -> configparser.ConfigParser:
    ret = configparser.ConfigParser()

    ret.add_section("core")
    ret.set("core", "repositoryformatversion", "0")
    ret.set("core", "filename", "false")
    ret.set("core", "bare", "false")

    return ret


def repo_create(path: str) -> GitRepository:
    """create a git repository.

    Args:
        path (str): the git repository path

    Returns:
        GitRepository: the gitrepository
    """

    repo = GitRepository(path, True)

    if os.path.exists(repo.worktree):
        if not os.path.isdir(repo.worktree):
            raise Exception(f"{path} is not a directory!")

        if os.path.exists(repo.gitdir) and os.listdir(repo.gitdir):
            raise Exception(f"{path} is not empty!")
    else:
        os.mkdir(repo.worktree)

    assert repo_dir(repo, "branches", mkdir=True)
    assert repo_dir(repo, "objects", mkdir=True)
    assert repo_dir(repo, "refs", "tags", mkdir=True)
    assert repo_dir(repo, "refs", "heads", mkdir=True)

    with open(repo_file(repo, "description"), "w") as f:
        f.write(
            "Unnamed repository; edit this file 'description' to name the repository.\n"
        )

    with open(repo_file(repo, "HEAD"), "w") as f:
        f.write("ref: refs/heads/master\n")

    with open(repo_file(repo, "config"), "w") as f:
        config = repo_default_config()
        config.write(f)

    return repo


def repo_find(path: str = ".", required: bool = True) -> GitRepository | None:
    """look for the git repository of current directory.
    Starting at the current directory and recursing back to '/'.

    Args:
        path (str, optional): the current directory path.
        required (bool, optional): raise exception if the repository doesn't exist. Defaults to True.

    Returns:
        GitRepository | None: return the GitRepository object if the repository exists, return None if it doesn't exist.
    """
    path = os.path.realpath(path)

    if os.path.isdir(os.path.join(path, ".git")):
        return GitRepository(path)

    parent = os.path.realpath(os.path.join(path, ".."))

    if parent == path:
        if required:
            raise Exception("No git directory.")
        else:
            return None

    return repo_find(parent, required)
