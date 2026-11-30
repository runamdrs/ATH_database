from db.database import (
    get_all_rewards,
    get_reward_by_id,
    insert_reward,
    update_reward,
    delete_reward,
)


def list_rewards():
    return get_all_rewards()


def get_reward_options():
    rewards = get_all_rewards()

    return {
        reward["RewardID"]:
            f'{reward["Description"]} ({reward["PointsRequired"]} points)'
        for reward in rewards
    }


def get_reward_details(reward_id):
    return get_reward_by_id(reward_id)


def add_reward(description, points_required, availability,
                expiration_date, sponsor_id):

    if not description.strip():
        return False, "Reward description is required."

    if points_required < 0:
        return False, "Points required cannot be negative."

    if availability < 0:
        return False, "Availability cannot be negative."

    try:
        insert_reward(
            description.strip(),
            points_required,
            availability,
            expiration_date,
            sponsor_id,
        )

        return True, "Reward added successfully."

    except Exception as exc:
        return False, f"Could not add reward: {exc}"


def edit_reward(reward_id, description, points_required,
                availability, expiration_date, sponsor_id):

    if not description.strip():
        return False, "Reward description is required."

    if points_required < 0:
        return False, "Points required cannot be negative."

    if availability < 0:
        return False, "Availability cannot be negative."

    try:
        affected = update_reward(
            reward_id,
            description.strip(),
            points_required,
            availability,
            expiration_date,
            sponsor_id,
        )

        if affected == 0:
            return False, "Reward was not found."

        return True, "Reward updated successfully."

    except Exception as exc:
        return False, f"Could not update reward: {exc}"


def remove_reward(reward_id):
    try:
        result = delete_reward(reward_id)

        if result.get("reward", 0) == 0:
            return False, "Reward was not found."

        return True, "Reward deleted successfully."

    except Exception as exc:
        return False, f"Could not delete reward: {exc}"