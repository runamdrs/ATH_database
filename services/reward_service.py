import mysql.connector

from db.database import (
    get_all_rewards, get_reward_by_id,
    insert_reward, update_reward, delete_reward,
)
from services.delete_summary import describe_related


def list_rewards():
    """Return every reward with its sponsor, cheapest first."""
    return get_all_rewards()


def get_reward_options():
    """Map RewardID -> "Description (N points)" for the manage form's
    dropdown, so users pick a reward instead of typing an ID."""
    return {
        reward["RewardID"]:
            f'{reward["Description"]} ({reward["PointsRequired"]} points)'
        for reward in get_all_rewards()
    }


def get_reward_details(reward_id):
    """Return one reward's current values (to pre-fill the update form)."""
    return get_reward_by_id(reward_id)


def check_reward_input(sponsor_id, description, points_required, availability):
    """Shared validation for add and update.
    Returns (error, values): error is None when the input is fine, and
    values is the cleaned-up (description,)."""
    description = (description or "").strip()
    values = (description,)

    if sponsor_id is None:
        return "Please choose a sponsor.", values
    if not description:
        return "Description is required.", values
    if len(description) > 255:
        return "Description must be 255 characters or fewer.", values
    if points_required is None or points_required < 0:
        return "Points required must be 0 or more.", values
    if availability is None or availability < 0:
        return "Availability must be 0 or more.", values

    return None, values


def add_reward(sponsor_id, description, points_required, availability,
               expiration_date):
    """Validate the input, then insert it. Returns (success, message)."""
    error, (description,) = check_reward_input(
        sponsor_id, description, points_required, availability
    )
    if error:
        return False, error

    try:
        insert_reward(sponsor_id, description, points_required, availability,
                      expiration_date)
    except mysql.connector.IntegrityError as e:
        if e.errno == 1452:  # foreign key violation
            return False, "That sponsor no longer exists."
        return False, f"Could not add reward: {e.msg}"
    except mysql.connector.Error as e:
        return False, f"Could not add reward: {e.msg}"

    return True, f'Added reward "{description}".'


def edit_reward(reward_id, sponsor_id, description, points_required,
                availability, expiration_date):
    """Validate the input, then update the reward. Returns (success, message)."""
    error, (description,) = check_reward_input(
        sponsor_id, description, points_required, availability
    )
    if error:
        return False, error

    try:
        updated = update_reward(reward_id, sponsor_id, description,
                                points_required, availability, expiration_date)
    except mysql.connector.IntegrityError as e:
        if e.errno == 1452:  # foreign key violation
            return False, "That sponsor no longer exists."
        return False, f"Could not update reward: {e.msg}"
    except mysql.connector.Error as e:
        return False, f"Could not update reward: {e.msg}"

    if updated == 0:
        return False, "No matching reward found."
    return True, f'Updated reward "{description}".'


def remove_reward(reward_id):
    """Delete the reward together with its redemptions, in one
    transaction. Returns (success, message)."""
    try:
        deleted = delete_reward(reward_id)
    except mysql.connector.IntegrityError as e:
        if e.errno == 1451:  # a table we did not account for points at it
            return False, "This reward is in use and cannot be deleted."
        return False, f"Could not delete reward: {e.msg}"
    except mysql.connector.Error as e:
        return False, f"Could not delete reward: {e.msg}"

    if deleted["reward"] == 0:
        return False, "No matching reward found."
    return True, "Deleted reward." + describe_related(deleted, "reward")
