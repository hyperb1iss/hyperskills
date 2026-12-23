"""The three ways a person gets saved."""


def sign_up(contacts, form):
    return contacts.add(form["email"], form.get("name", ""))


def import_rows(contacts, rows):
    return [contacts.add(row["email"], row.get("name", "")) for row in rows]


def sync_partner(contacts, people):
    return [contacts.add(person["mail"], person["full_name"]) for person in people]
