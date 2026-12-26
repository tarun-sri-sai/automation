import json
import logging
import pickle
import threading
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from pathlib import Path
from tempfile import NamedTemporaryFile


logging.getLogger("googleapiclient.discovery_cache").setLevel(logging.ERROR)


class YouTube:
    def __init__(self, client_id, client_secret, project_id):
        self._SCOPES = ['https://www.googleapis.com/auth/youtube.readonly']
        self._TOKEN_CACHE = Path("youtube-token.pkl")
        self._CRED_FILE_WEB_CONTENTS = {
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": (
                "https://www.googleapis.com/oauth2/v1/certs"
            ),
            "redirect_uris": [
                "http://localhost:80/"
            ]
        }

        self._client_id = client_id
        self._client_secret = client_secret
        self._project_id = project_id

        self._creds = None
        self._creds_lock = threading.Lock()

    def __repr__(self):
        return (
            f"YouTubeContext(project_id={self._project_id})"
        )

    @property
    def creds(self):
        with self._creds_lock:
            if self._creds is None and self._TOKEN_CACHE.exists():
                logging.debug(
                    f"cache hit for credentials at {self._TOKEN_CACHE}"
                )
                with open(self._TOKEN_CACHE, "rb") as f:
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
                        **(self._CRED_FILE_WEB_CONTENTS),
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
                    credential_file, self._SCOPES
                )
                self._creds = flow.run_local_server(port=80)

                Path(credential_file).unlink()

            if self._creds.expired and self._creds.refresh_token:
                logging.info("credentials expired, refreshing...")
                self._creds.refresh(Request())

            logging.debug(f"caching token at {self._TOKEN_CACHE}")
            with open(self._TOKEN_CACHE, "wb") as f:
                pickle.dump(self._creds, f)

            logging.info("initialized google credentials")
            return self._creds

    def _get_client(self):
        return build('youtube', 'v3', credentials=self.creds)
