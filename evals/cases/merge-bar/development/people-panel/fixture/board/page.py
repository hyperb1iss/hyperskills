"""Collect what a project page shows."""
from . import settings


def people_panel(directory, project):
    """Everyone on the project by name, people who are away last. None when the team is over PEOPLE_LIMIT."""
    if len(project["members"]) > settings.PEOPLE_LIMIT:
        return None
    people = [directory.person(member) for member in project["members"]]
    return sorted(people, key=lambda person: (person["away"], person["name"]))


def collect(directory, project):
    """Return the parts of the page."""
    return {
        "title": project["title"],
        "people": people_panel(directory, project),
        "people_link": f"/directory/projects/{project['id']}",
        "tasks": project["tasks"][:settings.TASKS_SHOWN],
    }
