import mysql.connector

from db.database import (
    get_all_recruiters, get_recruiter_by_id,
    insert_recruiter, update_recruiter, delete_recruiter,
)
from services.delete_summary import describe_related


def list_recruiters():
    """Return every recruiter, ordered by name."""
    return get_all_recruiters()


def get_recruiter_options():
    """Map RecruiterID -> "Name (Organization)" for the dropdowns, so users
    pick a recruiter instead of typing an ID. Organization is optional,
    so a recruiter without one is shown by name only."""
    return {
        recruiter["RecruiterID"]: (
            f'{recruiter["Name"]} ({recruiter["Organization"]})'
            if recruiter["Organization"] else recruiter["Name"]
        )
        for recruiter in get_all_recruiters()
    }


def get_recruiter_details(recruiter_id):
    """Return one recruiter's current values (to pre-fill the update form)."""
    return get_recruiter_by_id(recruiter_id)


def check_recruiter_input(name, organization, email):
    """Shared validation for add and update.
    Returns (error, values): error is None when the input is fine, and
    values is the cleaned-up (name, organization, email)."""
    name = (name or "").strip()
    organization = (organization or "").strip() or None  # optional: blank -> NULL
    email = (email or "").strip()
    values = (name, organization, email)

    if not name:
        return "Name is required.", values
    if len(name) > 100:
        return "Name must be 100 characters or fewer.", values
    if organization and len(organization) > 150:
        return "Organization must be 150 characters or fewer.", values
    if not email:
        return "Email is required.", values
    if "@" not in email:
        return "Please enter a valid email address.", values
    if len(email) > 150:
        return "Email must be 150 characters or fewer.", values

    return None, values


def add_recruiter(name, organization, email):
    """Validate the input, then insert it. Returns (success, message)."""
    error, (name, organization, email) = check_recruiter_input(
        name, organization, email
    )
    if error:
        return False, error

    try:
        insert_recruiter(name, organization, email)
    except mysql.connector.IntegrityError as e:
        if e.errno == 1062:  # recruiter.Email is UNIQUE in the schema
            return False, "A recruiter with that email already exists."
        return False, f"Could not add recruiter: {e.msg}"
    except mysql.connector.Error as e:
        return False, f"Could not add recruiter: {e.msg}"

    return True, f'Added recruiter "{name}".'


def edit_recruiter(recruiter_id, name, organization, email):
    """Validate the input, then update the recruiter. Returns (success, message)."""
    error, (name, organization, email) = check_recruiter_input(
        name, organization, email
    )
    if error:
        return False, error

    try:
        updated = update_recruiter(recruiter_id, name, organization, email)
    except mysql.connector.IntegrityError as e:
        if e.errno == 1062:  # recruiter.Email is UNIQUE in the schema
            return False, "A recruiter with that email already exists."
        return False, f"Could not update recruiter: {e.msg}"
    except mysql.connector.Error as e:
        return False, f"Could not update recruiter: {e.msg}"

    if updated == 0:
        return False, "No matching recruiter found."
    return True, f'Updated recruiter "{name}".'


def remove_recruiter(recruiter_id):
    """Delete the recruiter together with their interest in athletes,
    in one transaction. Returns (success, message)."""
    try:
        deleted = delete_recruiter(recruiter_id)
    except mysql.connector.IntegrityError as e:
        if e.errno == 1451:  # a table we did not account for points at it
            return False, "This recruiter is in use and cannot be deleted."
        return False, f"Could not delete recruiter: {e.msg}"
    except mysql.connector.Error as e:
        return False, f"Could not delete recruiter: {e.msg}"

    if deleted["recruiter"] == 0:
        return False, "No matching recruiter found."
    return True, "Deleted recruiter." + describe_related(deleted, "recruiter")
