from entity.player import Player
from entity.matchmaking_queue import MatchmakingQueue
from entity.matchmaking_strategy import RankedStrategy, CasualStrategy


def demonstrate_entities():
    player = Player(
        player_id=1,
        username="PlayerOne",
        region="Chennai",
        skill_rating=1000,
        status="Online"
    )

    print("PLAYER DETAILS")
    print("Player ID:", player.player_id)
    print("Username:", player.username)
    print("Region:", player.region)
    print("Skill Rating:", player.skill_rating)
    print("Status:", player.status)

    queue_entry = MatchmakingQueue(
        queue_entry_id=1,
        player_id=player.player_id,
        region=player.region,
        skill_rating=player.skill_rating
    )

    print("\nMATCHMAKING QUEUE DETAILS")
    print("Queue Entry ID:", queue_entry.queue_entry_id)
    print("Player ID:", queue_entry.player_id)
    print("Region:", queue_entry.region)
    print("Skill Rating:", queue_entry.skill_rating)
    print("Status:", queue_entry.status)


def demonstrate_polymorphism():
    queue_entries = [
        MatchmakingQueue(player_id=1, region="Chennai", skill_rating=1000),
        MatchmakingQueue(player_id=2, region="Chennai", skill_rating=1030),
        MatchmakingQueue(player_id=3, region="Chennai", skill_rating=1080),
        MatchmakingQueue(player_id=4, region="Chennai", skill_rating=1150)
    ]

    strategies = [
        RankedStrategy(skill_band=50),
        CasualStrategy(skill_band=200)
    ]

    print("\nPOLYMORPHISM DEMONSTRATION")

    for strategy in strategies:
        compatible_players = strategy.form_match(
            queue_entries,
            target_skill_rating=1000
        )

        print(
            type(strategy).__name__,
            "compatible players:",
            len(compatible_players)
        )

        for entry in compatible_players:
            print(
                "Player ID:",
                entry.player_id,
                "Skill Rating:",
                entry.skill_rating
            )


def demonstrate_rule_violations():
    print("\nVALIDATION DEMONSTRATION")

    try:
        Player(username="")
    except ValueError as error:
        print("Invalid username:", error)

    try:
        Player(skill_rating="Expert")
    except ValueError as error:
        print("Invalid skill rating:", error)

    try:
        MatchmakingQueue(player_id=-5)
    except ValueError as error:
        print("Invalid player ID:", error)


def main():
    demonstrate_entities()
    demonstrate_polymorphism()
    demonstrate_rule_violations()


if __name__ == "__main__":
    main()