import random

# Suit configuration and team mapping
SUITS = ["♠", "♥", "♦", "♣"]
RED_SUITS = {"♥", "♦"}
ALL_RANKS = ["Aces", "Kings", "Queens", "Jacks", "10s"]

def get_player_names():
    """Prompt user for headcount and player names."""
    print("==================================================")
    print("   PICKLEBALL CARD ROTATION GENERATOR (7-20)      ")
    print("==================================================")
    while True:
        try:
            count = int(input("Enter total headcount (7-20): "))
            if 7 <= count <= 20:
                break
            print("Please enter a number between 7 and 20.")
        except ValueError:
            print("Invalid input. Please enter a number.")

    players = []
    print(f"\nEnter names for all {count} players (Press ENTER for default names):")
    for i in range(1, count + 1):
        name = input(f"  Player {i}: ").strip()
        if not name:
            name = f"Player {i}"
        players.append(name)
    return players, count

def get_active_ranks(total_players):
    """Determine the exact number of card ranks needed."""
    full_ranks_count = total_players // 4
    remainder = total_players % 4
    num_ranks = full_ranks_count + (1 if remainder > 0 else 0)
    return ALL_RANKS[:num_ranks]

def build_deck(total_players, active_ranks):
    """
    Builds a deck where full ranks have 4 cards and the last rank has EXACTLY
    the remainder (1, 2, or 3 cards). This guarantees sit-outs never exceed 3.
    """
    deck = []
    full_ranks_count = total_players // 4
    remainder = total_players % 4

    for r_idx, rank in enumerate(active_ranks):
        if r_idx < full_ranks_count:
            num_cards = 4
        else:
            num_cards = remainder  # Only 1, 2, or 3 cards!

        for s_idx in range(num_cards):
            deck.append((rank, SUITS[s_idx]))

    return deck

def run_iteration(iteration_num, players, active_ranks, sit_outs):
    """Executes a single iteration with strict <= 3 sit-out guarantees."""
    deck = build_deck(len(players), active_ranks)
    assignments = {}

    # Identify which rank is full vs short in this deck setup
    full_ranks_count = len(players) // 4
    remainder = len(players) % 4
    
    # Priority rank for Game 1 is always the first full 4-card rank
    priority_rank = active_ranks[0]

    # Step 1: Priority Deal for Previous Sit-Outs (Fast-track to Game 1)
    if sit_outs:
        priority_cards = [c for c in deck if c[0] == priority_rank]
        
        # If we need to pull extra cards to assign all sit-outs, take from deck
        if len(priority_cards) < len(sit_outs):
            extra_needed = len(sit_outs) - len(priority_cards)
            other_cards = [c for c in deck if c[0] != priority_rank]
            random.shuffle(other_cards)
            priority_cards.extend(other_cards[:extra_needed])

        random.shuffle(priority_cards)
        for player in sit_outs:
            card = priority_cards.pop(0)
            assignments[player] = card
            deck.remove(card)

    # Step 2: Regular deal for remaining players
    remaining_players = [p for p in players if p not in assignments]
    random.shuffle(deck)
    for player in remaining_players:
        card = deck.pop(0)
        assignments[player] = card

    # Step 3: Group by Card Rank
    rank_groups = {rank: [] for rank in active_ranks}
    for player, (rank, suit) in assignments.items():
        rank_groups[rank].append((player, suit))

    # Step 4: Schedule Games (Full 4-player games first, short rank last)
    full_ranks = [r for r in active_ranks if len(rank_groups[r]) == 4]
    short_ranks = [r for r in active_ranks if 0 < len(rank_groups[r]) < 4]

    # Keep previous sit-outs in Game 1
    if sit_outs:
        sit_out_ranks = set(assignments[p][0] for p in sit_outs)
        for r in sit_out_ranks:
            if r in full_ranks:
                full_ranks.remove(r)
                full_ranks.insert(0, r)

    game_order = full_ranks + short_ranks

    # Step 5: Display Formatted Match Schedule
    print("\n" + "="*55)
    print(f"            ITERATION {iteration_num} MATCH SCHEDULE")
    print("="*55)

    if sit_outs:
        print(f"⏩ [Fast-Tracked to Game 1]: {', '.join(sit_outs)}")

    print("\n📋 DRAW SUMMARY:")
    for player, (rank, suit) in assignments.items():
        print(f"   • {player:<18} -->  [{rank:<6} {suit}]")

    new_sit_outs = []
    game_num = 1

    for rank in game_order:
        group = rank_groups[rank]
        if not group:
            continue

        if len(group) == 4:
            team_red = [(p, s) for p, s in group if s in RED_SUITS]
            team_black = [(p, s) for p, s in group if s not in RED_SUITS]

            # Even split fallback if suit balance altered by priority assignments
            if len(team_red) != 2 or len(team_black) != 2:
                team_red = group[:2]
                team_black = group[2:]

            r1_name, r1_suit = team_red[0]
            r2_name, r2_suit = team_red[1]
            b1_name, b1_suit = team_black[0]
            b2_name, b2_suit = team_black[1]

            print(f"\n┌─────────────────────────────────────────────────────┐")
            print(f"│ GAME {game_num}: {rank:<42} │")
            print(f"├─────────────────────────────────────────────────────┤")
            print(f"│ 🔴 Team Red   (Serves First) : {r1_name} ({r1_suit}) & {r2_name} ({r2_suit})")
            print(f"│ 🖤 Team Black                 : {b1_name} ({b1_suit}) & {b2_name} ({b2_suit})")
            print(f"└─────────────────────────────────────────────────────┘")
            game_num += 1
        else:
            new_sit_outs = [p for p, s in group]
            print(f"\n⚠️  SITTING OUT THIS ROUND ({len(new_sit_outs)} Player{'s' if len(new_sit_outs)>1 else ''}):")
            for p, s in group:
                print(f"   • {p} ({rank} {s})")
            print(f"   --> Fast-tracked to Game 1 for Iteration {iteration_num + 1}.")

    return new_sit_outs

def main():
    players, count = get_player_names()
    active_ranks = get_active_ranks(count)

    print(f"\n[Deck Ready] Optimized for {count} players using: {', '.join(active_ranks)}")

    try:
        iterations = int(input("\nHow many iterations to run? (e.g., 4 or 10): "))
    except ValueError:
        iterations = 4

    sit_outs = []

    for i in range(1, iterations + 1):
        sit_outs = run_iteration(i, players, active_ranks, sit_outs)
        if i < iterations:
            input("\nPress ENTER to generate the next iteration...")

    print("\n==================================================")
    print("   Session complete! Have great games!            ")
    print("==================================================")

if __name__ == "__main__":
    main()
