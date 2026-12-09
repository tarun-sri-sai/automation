from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor


class BranchProtections(ABC):
    def __init__(self, repos):
        self._repos = repos

    def verify(self):
        with ThreadPoolExecutor() as executor:
            list(executor.map(
                self._verify_repo,
                [repo["full_name"] for repo in self._repos.get()]
            ))

    @abstractmethod
    def _verify_repo(self, repo):
        pass
