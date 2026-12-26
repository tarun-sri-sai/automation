import json
import logging
import pickle
import threading
from abc import ABC, abstractmethod
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from pathlib import Path
from tempfile import NamedTemporaryFile


class Google(ABC):
    def __init__(self, client_id, client_secret, project_id):
        self._client_id = client_id
        self._client_secret = client_secret
        self._project_id = project_id

        self._creds = None
        self._creds_lock = threading.Lock()

    @abstractmethod
    def _scopes(self):
        pass

    @abstractmethod
    def _token_cache(self):
        pass

    @abstractmethod
    def _cred_file_web_contents(self):
        pass

    def __repr__(self):
        return (
            f"GoogleContext(project_id={self._project_id})"
        )

    @abstractmethod
    def _get_client(self):
        pass

    @property
    def creds(self):
        token_cache = self._token_cache()

        with self._creds_lock:
            if self._creds is None and token_cache.exists():
                logging.debug(
                    f"cache hit for credentials at {token_cache}"
                )
                with open(token_cache, "rb") as f:
                    self._creds = pickle.load(f)

            if (
                self._creds is not None and self._creds.valid and
                not self._creds.expired
            ):
                logging.debug(f"valid credentials, not updating cache")
                return self._creds

            if self._creds is None or not self._creds.valid:
                logging.info("invalid or empty credentials, logging in...")
                cred_file_contents = {
                    "web": {
                        **(self._cred_file_web_contents()),
                        "client_id": self._client_id,
                        "client_secret": self._client_secret,
                        "project_id": self._project_id
                    }
                }

                with NamedTemporaryFile(
                    mode='w', delete=False, suffix='.json'
                ) as f:
                    f.write(json.dumps(cred_file_contents))
                    credential_file = f.name
                flow = InstalledAppFlow.from_client_secrets_file(
                    credential_file, self._scopes()
                )
                self._creds = flow.run_local_server(port=80)

                Path(credential_file).unlink()

            if self._creds.expired and self._creds.refresh_token:
                logging.info("credentials expired, refreshing...")
                self._creds.refresh(Request())

            logging.debug(f"caching token at {token_cache}")
            with open(token_cache, "wb") as f:
                pickle.dump(self._creds, f)

            logging.info("initialized google credentials")
            return self._creds
