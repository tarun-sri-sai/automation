import sys
from argparse import ArgumentParser

import huggingface_hub as hf
from huggingface_hub.errors import (
    EntryNotFoundError,
    GatedRepoError,
    RepositoryNotFoundError,
    RevisionNotFoundError,
)


def main():
    parser = ArgumentParser(
        description="Download a model from Hugging Face Hub"
    )
    parser.add_argument(
        "model_name",
        type=str,
        help="Name of the model to download (e.g., 'bert-base-uncased')"
    )
    parser.add_argument(
        "filename",
        type=str,
        help="Path of the file inside the repo (e.g., 'config.json')"
    )
    parser.add_argument(
        "-r", "--revision",
        default="main",
        help="Branch, tag, or commit hash (default: main)"
    )
    parser.add_argument(
        "-o", "--output-dir",
        default=None,
        help="Directory to save into (default: the Hugging Face cache)"
    )
    args = parser.parse_args()

    try:
        path = hf.hf_hub_download(
            repo_id=args.model_name,
            filename=args.filename,
            revision=args.revision,
            local_dir=args.output_dir,
        )
    except GatedRepoError:
        sys.exit(
            f"Error: '{args.model_name}' is gated. Request access on its "
            "model page and check that HF_TOKEN is set."
        )
    except RepositoryNotFoundError:
        sys.exit(
            f"Error: repository '{args.model_name}' not found. If it is "
            "private, check that HF_TOKEN is set and has access."
        )
    except RevisionNotFoundError:
        sys.exit(f"Error: revision '{args.revision}' not found.")
    except EntryNotFoundError:
        sys.exit(f"Error: file '{args.filename}' not found in the repository.")

    print(path)


if __name__ == "__main__":
    main()
