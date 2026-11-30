from db.database import (
    get_all_recruiters,
    get_recruiter_by_id,
    insert_recruiter,
    update_recruiter,
    delete_recruiter,
)


def list_recruiters():
    return get_all_recruiters()


def get_recruiter_options():
    recruiters = get_all_recruiters()

    return {
        recruiter["RecruiterID"]:
            f'{recruiter["Name"]} ({recruiter["Organization"]})'
        for recruiter in recruiters
    }


def get_recruiter_details(recruiter_id):
    return get_recruiter_by_id(recruiter_id)


def add_recruiter(name, organization, email):
    if not name.strip():
        return False, "Recruiter name is required."

    if not organization.strip():
        return False, "Organization is required."

    if not email.strip():
        return False, "Email is required."

    try:
        insert_recruiter(
            name.strip(),
            organization.strip(),
            email.strip(),
        )
        return True, "Recruiter added successfully."
    except Exception as exc:
        return False, f"Could not add recruiter: {exc}"


def edit_recruiter(recruiter_id, name, organization, email):
    if not name.strip():
        return False, "Recruiter name is required."

    if not organization.strip():
        return False, "Organization is required."

    if not email.strip():
        return False, "Email is required."

    try:
        affected = update_recruiter(
            recruiter_id,
            name.strip(),
            organization.strip(),
            email.strip(),
        )

        if affected == 0:
            return False, "Recruiter was not found."

        return True, "Recruiter updated successfully."

    except Exception as exc:
        return False, f"Could not update recruiter: {exc}"


def remove_recruiter(recruiter_id):
    try:
        result = delete_recruiter(recruiter_id)

        if result.get("recruiter", 0) == 0:
            return False, "Recruiter was not found."

        return True, "Recruiter deleted successfully."

    except Exception as exc:
        return False, f"Could not delete recruiter: {exc}"