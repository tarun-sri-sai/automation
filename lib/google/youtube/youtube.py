import logging
from googleapiclient.discovery import build
from pathlib import Path
from lib.google.google import Google


logging.getLogger("googleapiclient.discovery_cache").setLevel(logging.ERROR)


class YouTube(Google):
    def _scopes(self):
        return ['https://www.googleapis.com/auth/youtube.readonly']

    def _token_cache(self):
        return Path("youtube-token.pkl")

    def _cred_file_web_contents(self):
        return {
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": (
                "https://www.googleapis.com/oauth2/v1/certs"
            ),
            "redirect_uris": [
                "http://localhost:80/"
            ]
        }

    def __repr__(self):
        return (
            f"YouTubeContext(project_id={self._project_id})"
        )

    def _get_client(self):
        return build('youtube', 'v3', credentials=self.creds)
