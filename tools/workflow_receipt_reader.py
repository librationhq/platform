"""Read a workflow publisher's GitHub PR conversation receipts."""

import re
from collections.abc import Callable
from dataclasses import dataclass

from tools.workflow_transfer import ReceiptComment, ReceiptPending


_REPOSITORY_FIELDS = "id databaseId nameWithOwner"
_PR_FIELDS = "id fullDatabaseId number"
_COMMENT_FIELDS = "id fullDatabaseId author { __typename ... on Bot { id databaseId } }"
_LIST_QUERY = f"""
query($owner: String!, $name: String!, $number: Int!, $cursor: String) {{
  repository(owner: $owner, name: $name) {{
    {_REPOSITORY_FIELDS}
    pullRequest(number: $number) {{
      {_PR_FIELDS}
      comments(first: 100, after: $cursor) {{
        totalCount pageInfo {{ hasNextPage endCursor }} nodes {{ {_COMMENT_FIELDS} }}
      }}
    }}
  }}
}}
"""
_COMMENT_QUERY = f"""
query($id: ID!) {{
  node(id: $id) {{
    __typename
    ... on IssueComment {{
      {_COMMENT_FIELDS}
      body createdAt updatedAt lastEditedAt includesCreatedEdit editor {{ __typename }}
      userContentEdits(first: 1) {{ totalCount pageInfo {{ hasNextPage }} }}
      issue {{ id }}
      pullRequest {{ {_PR_FIELDS} repository {{ {_REPOSITORY_FIELDS} }} }}
    }}
  }}
}}
"""


@dataclass(frozen=True)
class GitHubReceiptScope:
    """Trusted destination and registered publisher identities supplied by the caller."""

    repository: str
    repository_id: int
    repository_node_id: str
    pull_request: int
    pull_request_id: int
    pull_request_node_id: str
    publisher: str
    bot_id: int
    bot_node_id: str
    app_id: int
    app_node_id: str

    def __post_init__(self):
        ids = (self.repository_id, self.pull_request, self.pull_request_id, self.bot_id, self.app_id)
        names = (self.repository, self.repository_node_id, self.pull_request_node_id, self.publisher,
                 self.bot_node_id, self.app_node_id)
        if (any(type(value) is not int or value < 1 for value in ids)
                or any(not isinstance(value, str) or not value for value in names)
                or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", self.repository)
                or {".", ".."}.intersection(self.repository.split("/"))):
            raise ReceiptPending("incomplete registered GitHub receipt scope")


def _read(response_from, *args):
    try:
        response = response_from(*args)
    except Exception:
        raise ReceiptPending("authenticated GitHub receipt read failed") from None
    if not isinstance(response, dict) or "errors" in response:
        raise ReceiptPending("authenticated GitHub receipt read failed")
    return response


class GitHubReceiptReader:
    """Supply #988 with authenticated comments using caller-authenticated GitHub reads.

    The callbacks must perform native GitHub GraphQL queries and REST GETs,
    return decoded JSON (including the GraphQL envelope), and raise on HTTP
    errors. Supply a fresh registered scope from the publisher's authority.
    Enumeration checks consistency across pages. GitHub supplies no atomic
    snapshot of a conversation through these reads.
    """

    def __init__(self, scope: GitHubReceiptScope,
                 graphql: Callable[[str, dict], object], rest_get: Callable[[str], object]):
        self.scope = scope
        self._graphql = graphql
        self._rest_get = rest_get

    def list_comments(self, repository: str, pull_request: int) -> tuple[ReceiptComment, ...]:
        if (type(pull_request) is not int
                or (repository, pull_request) != (self.scope.repository, self.scope.pull_request)):
            raise ReceiptPending("GitHub receipt read is outside its registered scope")
        try:
            candidates = self._candidates()
            return tuple(self._confirm(node_id, comment_id) for node_id, comment_id in candidates)
        except (KeyError, TypeError, UnicodeError):
            raise ReceiptPending("incomplete GitHub receipt evidence") from None

    def create_comment(self, repository: str, pull_request: int, body: str) -> None:
        raise ReceiptPending("GitHub receipt reader is read-only")

    def _repository_matches(self, repository):
        scope = self.scope
        return (isinstance(repository, dict) and repository["id"] == scope.repository_node_id
                and type(repository["databaseId"]) is int and repository["databaseId"] == scope.repository_id
                and repository["nameWithOwner"] == scope.repository)

    def _pr_matches(self, pr):
        scope = self.scope
        return (isinstance(pr, dict) and pr["id"] == scope.pull_request_node_id
                and pr["fullDatabaseId"] == str(scope.pull_request_id)
                and type(pr["number"]) is int and pr["number"] == scope.pull_request)

    def _candidates(self):
        scope = self.scope
        owner, name = scope.repository.split("/")
        cursor = None
        count = None
        cursors, node_ids, comment_ids = set(), set(), set()
        candidates = []
        while True:
            response = _read(self._graphql, _LIST_QUERY, {
                "owner": owner, "name": name, "number": scope.pull_request, "cursor": cursor,
            })
            repository = response["data"]["repository"]
            if not self._repository_matches(repository) or not self._pr_matches(repository["pullRequest"]):
                raise ReceiptPending("GitHub conversation does not match the registered receipt scope")
            page = repository["pullRequest"]["comments"]
            page_count, nodes = page["totalCount"], page["nodes"]
            if (type(page_count) is not int or page_count < 0 or not isinstance(nodes, list)
                    or (count is not None and page_count != count)):
                raise ReceiptPending("inconsistent GitHub conversation pagination")
            count = page_count
            for node in nodes:
                node_id, full_id = node["id"], node["fullDatabaseId"]
                if (not isinstance(node_id, str) or not node_id
                        or not isinstance(full_id, str) or not re.fullmatch(r"[1-9][0-9]{0,19}", full_id)):
                    raise ReceiptPending("invalid GitHub conversation comment identity")
                if node_id in node_ids or full_id in comment_ids:
                    raise ReceiptPending("repeated comment in GitHub conversation pagination")
                node_ids.add(node_id)
                comment_ids.add(full_id)
                if self._publisher_bot(node["author"]):
                    candidates.append((node_id, int(full_id)))
            has_next, cursor = page["pageInfo"]["hasNextPage"], page["pageInfo"]["endCursor"]
            if (len(node_ids) > count or has_next is not (len(node_ids) < count)
                    or (nodes and (not isinstance(cursor, str) or not cursor or cursor in cursors))
                    or (not nodes and (has_next or cursor is not None))):
                raise ReceiptPending("incomplete GitHub conversation pagination")
            if not has_next:
                return candidates
            cursors.add(cursor)

    def _publisher_bot(self, author):
        kind = author["__typename"]
        if not isinstance(kind, str) or not kind:
            raise ReceiptPending("unknown GitHub comment author identity")
        if kind != "Bot":
            return False
        bot_id, bot_node = author["databaseId"], author["id"]
        if type(bot_id) is not int or bot_id < 1 or not isinstance(bot_node, str) or not bot_node:
            raise ReceiptPending("incomplete GitHub bot identity")
        same_id, same_node = bot_id == self.scope.bot_id, bot_node == self.scope.bot_node_id
        if same_id != same_node:
            raise ReceiptPending("inconsistent GitHub publisher bot identity")
        return same_id

    def _confirm(self, node_id, comment_id):
        scope = self.scope
        node = _read(self._graphql, _COMMENT_QUERY, {"id": node_id})["data"]["node"]
        if node is None:
            raise ReceiptPending("GitHub receipt comment is unavailable")
        if (node["__typename"] != "IssueComment" or node["id"] != node_id
                or node["fullDatabaseId"] != str(comment_id) or not self._publisher_bot(node["author"])):
            raise ReceiptPending("GitHub receipt comment identity changed")
        pr = node["pullRequest"]
        if (not self._pr_matches(pr) or not self._repository_matches(pr["repository"])
                or node["issue"]["id"] != scope.pull_request_node_id):
            raise ReceiptPending("GitHub receipt comment does not match the registered scope")
        edits = node["userContentEdits"]
        created = node["createdAt"]
        if (node["lastEditedAt"] is not None or node["editor"] is not None or node["includesCreatedEdit"] is not False
                or type(edits["totalCount"]) is not int or edits["totalCount"] != 0
                or edits["pageInfo"]["hasNextPage"] is not False
                or not isinstance(created, str) or not created or node["updatedAt"] != created):
            raise ReceiptPending("GitHub receipt edit state is not clean")

        rest = _read(self._rest_get, f"repos/{scope.repository}/issues/comments/{comment_id}")
        user, app = rest["user"], rest["performed_via_github_app"]
        if (type(rest["id"]) is not int or rest["id"] != comment_id or rest["node_id"] != node_id
                or user["type"] != "Bot" or type(user["id"]) is not int or user["id"] != scope.bot_id
                or user["node_id"] != scope.bot_node_id or type(app["id"]) is not int or app["id"] != scope.app_id
                or app["node_id"] != scope.app_node_id):
            raise ReceiptPending("GitHub REST receipt identity does not match the registered publisher")
        if rest["issue_url"] != f"https://api.github.com/repos/{scope.repository}/issues/{scope.pull_request}":
            raise ReceiptPending("GitHub REST receipt does not match the registered scope")
        if rest["created_at"] != created or rest["updated_at"] != created:
            raise ReceiptPending("GitHub receipt edit state disagrees across reads")
        body, rest_body = node["body"], rest["body"]
        if (not isinstance(body, str) or not isinstance(rest_body, str)
                or body.encode("utf-8") != rest_body.encode("utf-8")):
            raise ReceiptPending("GitHub receipt bytes disagree across reads")
        return ReceiptComment(comment_id, scope.repository, scope.pull_request, scope.publisher, body)
