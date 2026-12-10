
from concurrent.futures import ThreadPoolExecutor, as_completed


def notify_player_client(player_id, match_id):
    message = f"Match {match_id} has been formed."

    return {
        "player_id": player_id,
        "message": message
    }


def fan_out_match_found(match_id, player_ids):
    notifications = []

    with ThreadPoolExecutor() as executor:
        futures = [
            executor.submit(
                notify_player_client,
                player_id,
                match_id
            )
            for player_id in player_ids
        ]

        for future in as_completed(futures):
            notifications.append(future.result())

    return notifications
