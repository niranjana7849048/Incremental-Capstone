
def get_players_by_status(players, status):
    return [
        player
        for player in players
        if player.status == status
    ]


def get_queue_depth_by_region(entries):
    queue_depth = {}

    for entry in entries:
        region = entry.region
        queue_depth[region] = queue_depth.get(region, 0) + 1

    return queue_depth


def get_long_waiting_players(entries, now, threshold):
    return [
        entry
        for entry in entries
        if now - entry.joined_at >= threshold
    ]


def get_top_players(players, top_n):
    if top_n <= 0:
        return []

    return sorted(
        players,
        key=lambda player: player.skill_rating,
        reverse=True
    )[:top_n]
