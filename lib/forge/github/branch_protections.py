import logging
from lib.forge.branch_protections import BranchProtections

GITHUB_API_VERSION = "2022-11-28"


class GithubBranchProtections(BranchProtections):
    def __init__(self, client, repos):
        super().__init__(repos)
        self._client = client

    def _get(self, repo):
        headers = {"X-GitHub-Api-Version": GITHUB_API_VERSION}
        endpoint = f"/repos/{repo}/rulesets"
        params = {"per_page": 100}
        rulesets = []

        response = self._client.make_request(
            "GET", endpoint, params=params, headers=headers
        )
        while True:
            for ruleset in response.json():
                if ruleset.get("name") != "**" or ruleset.get("target") != "branch":
                    continue

                detail = self._client.make_request(
                    "GET",
                    f"{endpoint}/{ruleset['id']}",
                    headers=headers,
                )
                rulesets.append(detail.json())

            next_url = response.links.get("next", {}).get("url")
            if not next_url:
                break

            response = self._client.make_request(
                "GET", full_url=next_url, headers=headers
            )

        return rulesets

    @staticmethod
    def _normalize_rules(rules):
        if not isinstance(rules, list):
            return rules

        return sorted(
            rules,
            key=lambda rule: rule.get("type", "") if isinstance(rule, dict)
            else "",
        )

    def _verify_repo(self, repo):
        logging.debug(f"verifying repo '{repo}'")

        check_lists = {
            "**": {
                "name": "**",
                "target": "branch",
                "source_type": "Repository",
                "enforcement": "active",
                "bypass_actors": [],
                "conditions": {
                    "ref_name": {
                        "include": ["refs/heads/**"],
                        "exclude": [],
                    }
                },
                "rules": [
                    {"type": "deletion"},
                    {"type": "non_fast_forward"},
                ],
            }
        }

        verified = set()
        for ruleset in self._get(repo):
            rule_name = ruleset.get("name")
            if rule_name not in check_lists:
                continue

            verified.add(rule_name)
            for key, expected_val in check_lists[rule_name].items():
                actual_val = ruleset.get(key)
                if key == "rules":
                    actual_val = self._normalize_rules(actual_val)
                    expected_val = self._normalize_rules(expected_val)

                if actual_val == expected_val:
                    continue

                logging.info(
                    f"[{repo}] {rule_name}: {key} is {actual_val}, expected "
                    f"{expected_val}"
                )

        if len(verified) < len(check_lists):
            logging.info(
                f"[{repo}] required rulesets not found: "
                f"{set(check_lists.keys()) - verified}"
            )
