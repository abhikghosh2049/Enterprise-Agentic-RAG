ROLE_PERMISSIONS: dict[str, set[str]] = {
    "Project Manager": {"Gmail", "Notion", "Jira"},
    "Engineer": {"Gmail", "Notion", "Jira"},
    "Intern": {"Gmail", "Notion"},  # Interns cannot access Jira blockers/deadlines
}


def get_authorized_sources(role: str, requested_sources: list[str]) -> list[str]:
    """Intersects the user's role permissions with the requested workspaces."""
    allowed_for_role = ROLE_PERMISSIONS.get(role, set())
    return [src for src in requested_sources if src in allowed_for_role]