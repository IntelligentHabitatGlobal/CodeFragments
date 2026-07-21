import random
import streamlit as st

# Page Configuration for Mobile
st.set_page_config(page_title="Pickleball Rotation", page_icon="🏓", layout="centered")

# Suit configuration and team mapping
SUITS = ["♠", "♥", "♦", "♣"]
RED_SUITS = {"♥", "♦"}
ALL_RANKS = ["Aces", "Kings", "Queens", "Jacks", "10s"]

def get_active_ranks(total_players):
    full_ranks_count = total_players // 4
    remainder = total_players % 4
    num_ranks = full_ranks_count + (1 if remainder > 0 else 0)
    return ALL_RANKS[:num_ranks]

def build_deck(total_players, active_ranks):
    deck = []
    full_ranks_count = total_players // 4
    remainder = total_players % 4

    for r_idx, rank in enumerate(active_ranks):
        num_cards = 4 if r_idx < full_ranks_count else remainder
        for s_idx in range(num_cards):
            deck.append((rank, SUITS[s_idx]))
    return deck

# --- APP HEADER ---
st.title("🏓 Pickleball Rotation Generator")
st.caption("Optimized for 7 to 20 players on 1 court")

# --- STEP 1: SETUP ---
st.subheader("1. Session Setup")
count = st.number_input("Total Players", min_value=7, max_value=20, value=11, step=1)

# Default player names input
with st.expander("Edit Player Names (Optional)", expanded=False):
    players = []
    for i in range(1, count + 1):
        name = st.text_input(f"Player {i}", value=f"Player {i}", key=f"p_{i}")
        players.append(name)

active_ranks = get_active_ranks(count)
st.info(f"**Deck Config:** {count} players using **{', '.join(active_ranks)}**")

# --- SESSION STATE MANAGEMENT ---
if "iteration" not in st.session_state:
    st.session_state.iteration = 0
    st.session_state.sit_outs = []

col1, col2 = st.columns(2)

with col1:
    if st.button("🔄 Generate Next Round", type="primary", use_container_width=True):
        st.session_state.iteration += 1

with col2:
    if st.button("⚠️ Reset Session", use_container_width=True):
        st.session_state.iteration = 0
        st.session_state.sit_outs = []
        st.rerun()

# --- STEP 2: ITERATION DISPLAY ---
if st.session_state.iteration > 0:
    st.divider()
    st.subheader(f"Iteration {st.session_state.iteration} Match Schedule")

    sit_outs = st.session_state.sit_outs
    deck = build_deck(len(players), active_ranks)
    assignments = {}

    priority_rank = active_ranks[0]

    # Handle Priority Sit-outs from Previous Round
    if sit_outs:
        st.warning(f"⏩ **Fast-Tracked to Game 1:** {', '.join(sit_outs)}")
        priority_cards = [c for c in deck if c[0] == priority_rank]
        if len(priority_cards) < len(sit_outs):
            extra_needed = len(sit_outs) - len(priority_cards)
            other_cards = [c for c in deck if c[0] != priority_rank]
            random.shuffle(other_cards)
            priority_cards.extend(other_cards[:extra_needed])

        random.shuffle(priority_cards)
        for p in sit_outs:
            card = priority_cards.pop(0)
            assignments[p] = card
            deck.remove(card)

    # Deal remaining players
    remaining_players = [p for p in players if p not in assignments]
    random.shuffle(deck)
    for p in remaining_players:
        assignments[p] = deck.pop(0)

    # Group by rank
    rank_groups = {rank: [] for rank in active_ranks}
    for p, (rank, suit) in assignments.items():
        rank_groups[rank].append((p, suit))

    full_ranks = [r for r in active_ranks if len(rank_groups[r]) == 4]
    short_ranks = [r for r in active_ranks if 0 < len(rank_groups[r]) < 4]

    if sit_outs:
        sit_out_ranks = set(assignments[p][0] for p in sit_outs)
        for r in sit_out_ranks:
            if r in full_ranks:
                full_ranks.remove(r)
                full_ranks.insert(0, r)

    game_order = full_ranks + short_ranks
    new_sit_outs = []
    game_num = 1

    for rank in game_order:
        group = rank_groups[rank]
        if not group:
            continue

        if len(group) == 4:
            team_red = [(p, s) for p, s in group if s in RED_SUITS]
            team_black = [(p, s) for p, s in group if s not in RED_SUITS]

            if len(team_red) != 2 or len(team_black) != 2:
                team_red, team_black = group[:2], group[2:]

            r1, r2 = team_red[0], team_red[1]
            b1, b2 = team_black[0], team_black[1]

            with st.container():
                st.markdown(f"### 🏸 Game {game_num}: {rank}")
                st.markdown(f"🔴 **Team Red (Serves First):** {r1[0]} ({r1[1]}) & {r2[0]} ({r2[1]})")
                st.markdown(f"🖤 **Team Black:** {b1[0]} ({b1[1]}) & {b2[0]} ({b2[1]})")
                st.divider()
            game_num += 1
        else:
            new_sit_outs = [p for p, s in group]
            st.error(f"⚠️ **Sitting Out Round {st.session_state.iteration}:** {', '.join(new_sit_outs)}")
            st.caption("--> Fast-tracked to Game 1 in the next round.")

    # Save sit-outs for next iteration
    st.session_state.sit_outs = new_sit_outs
