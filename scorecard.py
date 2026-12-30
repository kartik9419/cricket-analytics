
from database import get_connection


# ==================================================
# HELPERS
# ==================================================

def overs_text(balls):
    return f"{balls // 6}.{balls % 6}"


def print_line():
    print("-" * 75)


# ==================================================
# LOAD INNINGS
# ==================================================

def get_innings(match_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, innings_number, batting_team, bowling_team,
               total_runs, wickets, legal_balls, extras
        FROM scoring_innings
        WHERE match_id = ?
        ORDER BY innings_number
    """, (match_id,))

    innings = cursor.fetchall()
    conn.close()

    return innings


# ==================================================
# LOAD DELIVERIES
# ==================================================

def get_deliveries(innings_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT striker, non_striker, bowler,
               batter_runs, extras_type, extras_runs,
               total_runs, is_legal, is_wicket,
               wicket_type, dismissed_batter
        FROM scoring_deliveries
        WHERE innings_id = ?
        ORDER BY id
    """, (innings_id,))

    deliveries = cursor.fetchall()
    conn.close()

    return deliveries


# ==================================================
# CALCULATE PLAYER BATTING STATISTICS
# ==================================================

def calculate_batting(deliveries):

    batting = {}

    for delivery in deliveries:

        (
            striker, non_striker, bowler,
            batter_runs, extras_type, extras_runs,
            total_runs, is_legal, is_wicket,
            wicket_type, dismissed_batter
        ) = delivery

        if striker not in batting:
            batting[striker] = {
                "runs": 0,
                "balls": 0,
                "fours": 0,
                "sixes": 0,
                "out": False,
                "dismissal": "Not out"
            }

        player = batting[striker]

        player["runs"] += batter_runs

        # A wide is not counted as a ball faced.
        # A no-ball is counted as a ball faced.
        if extras_type != "wide":
            player["balls"] += 1

        if batter_runs == 4:
            player["fours"] += 1

        elif batter_runs == 6:
            player["sixes"] += 1

        if is_wicket and dismissed_batter:

            if dismissed_batter not in batting:
                batting[dismissed_batter] = {
                    "runs": 0,
                    "balls": 0,
                    "fours": 0,
                    "sixes": 0,
                    "out": False,
                    "dismissal": "Not out"
                }

            batting[dismissed_batter]["out"] = True
            batting[dismissed_batter]["dismissal"] = wicket_type

    return batting


# ==================================================
# CALCULATE BOWLING STATISTICS
# ==================================================

def calculate_bowling(deliveries):

    bowling = {}

    for delivery in deliveries:

        (
            striker, non_striker, bowler,
            batter_runs, extras_type, extras_runs,
            total_runs, is_legal, is_wicket,
            wicket_type, dismissed_batter
        ) = delivery

        if bowler not in bowling:
            bowling[bowler] = {
                "balls": 0,
                "runs": 0,
                "wickets": 0,
                "over_runs": 0,
                "over_legal_balls": 0,
                "maidens": 0
            }

        player = bowling[bowler]

        if is_legal:
            player["balls"] += 1
            player["over_legal_balls"] += 1

        # Wides and no-balls are charged to the bowler.
        # Byes, leg-byes and penalty runs are not.
        if extras_type in ("wide", "no_ball"):
            runs_charged = batter_runs + extras_runs
        else:
            runs_charged = batter_runs

        player["runs"] += runs_charged
        player["over_runs"] += runs_charged

        # Bowler-credited wickets.
        if is_wicket:
            if wicket_type not in (
                "run_out",
                "retired_out",
                "obstructing_field"
            ):
                player["wickets"] += 1

        # Maiden over calculation.
        if is_legal and player["over_legal_balls"] == 6:

            if player["over_runs"] == 0:
                player["maidens"] += 1

            player["over_runs"] = 0
            player["over_legal_balls"] = 0

    return bowling


# ==================================================
# EXTRAS SUMMARY
# ==================================================

def calculate_extras(deliveries):

    extras = {
        "wide": 0,
        "no_ball": 0,
        "bye": 0,
        "leg_bye": 0,
        "penalty": 0
    }

    for delivery in deliveries:

        extras_type = delivery[4]
        extras_runs = delivery[5]

        if extras_type in extras:
            extras[extras_type] += extras_runs

    return extras


# ==================================================
# FALL OF WICKETS
# ==================================================

def calculate_fall_of_wickets(deliveries):

    total_runs = 0
    legal_balls = 0
    wickets = []

    for delivery in deliveries:

        (
            striker, non_striker, bowler,
            batter_runs, extras_type, extras_runs,
            delivery_runs, is_legal, is_wicket,
            wicket_type, dismissed_batter
        ) = delivery

        total_runs += delivery_runs

        if is_legal:
            legal_balls += 1

        if is_wicket and dismissed_batter:

            wickets.append({
                "number": len(wickets) + 1,
                "score": total_runs,
                "player": dismissed_batter,
                "overs": overs_text(legal_balls)
            })

    return wickets


# ==================================================
# DISPLAY BATTING SCORECARD
# ==================================================

def display_batting(batting):

    print("\nBATTING SCORECARD")
    print_line()

    print(
        f"{'Batter':20} {'Dismissal':17} "
        f"{'R':>4} {'B':>4} {'4s':>4} {'6s':>4} {'SR':>8}"
    )

    print_line()

    for name, stats in batting.items():

        strike_rate = (
            stats["runs"] / stats["balls"] * 100
            if stats["balls"] else 0
        )

        dismissal = (
            "out (" + str(stats["dismissal"]) + ")"
            if stats["out"] else "not out"
        )

        print(
            f"{name[:20]:20} {dismissal[:17]:17} "
            f"{stats['runs']:>4} "
            f"{stats['balls']:>4} "
            f"{stats['fours']:>4} "
            f"{stats['sixes']:>4} "
            f"{strike_rate:>8.2f}"
        )

    print_line()


# ==================================================
# DISPLAY BOWLING SCORECARD
# ==================================================

def display_bowling(bowling):

    print("\nBOWLING SCORECARD")
    print_line()

    print(
        f"{'Bowler':20} {'O':>5} {'M':>4} "
        f"{'R':>5} {'W':>4} {'Econ':>8}"
    )

    print_line()

    for name, stats in bowling.items():

        overs = overs_text(stats["balls"])

        economy = (
            stats["runs"] / (stats["balls"] / 6)
            if stats["balls"] else 0
        )

        print(
            f"{name[:20]:20} "
            f"{overs:>5} "
            f"{stats['maidens']:>4} "
            f"{stats['runs']:>5} "
            f"{stats['wickets']:>4} "
            f"{economy:>8.2f}"
        )

    print_line()


# ==================================================
# DISPLAY EXTRAS
# ==================================================

def display_extras(extras):

    total = sum(extras.values())

    print("\nEXTRAS")
    print_line()

    print("Wides:", extras["wide"])
    print("No-balls:", extras["no_ball"])
    print("Byes:", extras["bye"])
    print("Leg-byes:", extras["leg_bye"])
    print("Penalty:", extras["penalty"])
    print("Total extras:", total)

    print_line()


# ==================================================
# DISPLAY FALL OF WICKETS
# ==================================================

def display_fall_of_wickets(wickets):

    print("\nFALL OF WICKETS")
    print_line()

    if not wickets:
        print("No wickets recorded.")

    for wicket in wickets:

        print(
            f"{wicket['number']}-{wicket['score']} "
            f"({wicket['player']}, {wicket['overs']} overs)"
        )

    print_line()


# ==================================================
# DISPLAY ONE INNINGS
# ==================================================

def display_innings(innings):

    (
        innings_id, innings_number, batting_team,
        bowling_team, total_runs, total_wickets,
        legal_balls, saved_extras
    ) = innings

    deliveries = get_deliveries(innings_id)

    batting = calculate_batting(deliveries)
    bowling = calculate_bowling(deliveries)
    extras = calculate_extras(deliveries)
    fall_of_wickets = calculate_fall_of_wickets(deliveries)

    print("\n\n==============================================")
    print(f"INNINGS {innings_number}")
    print("==============================================")

    print(f"{batting_team} vs {bowling_team}")

    print(
        f"\n{batting_team}: {total_runs}/{total_wickets}"
    )

    print("Overs:", overs_text(legal_balls))

    display_batting(batting)
    display_extras(extras)
    display_bowling(bowling)
    display_fall_of_wickets(fall_of_wickets)


# ==================================================
# COMPLETE MATCH SCORECARD
# ==================================================

def display_match_scorecard(match_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT team1, team2, format, venue, match_date
        FROM scoring_matches
        WHERE id = ?
    """, (match_id,))

    match = cursor.fetchone()
    conn.close()

    if not match:
        print("Match not found.")
        return

    team1, team2, format_name, venue, match_date = match

    print("\n")
    print("=" * 75)
    print("                 CRICKET MATCH SCORECARD")
    print("=" * 75)

    print(f"Match: {team1} vs {team2}")
    print("Format:", format_name)
    print("Venue:", venue or "Not entered")
    print("Date:", match_date)

    innings_list = get_innings(match_id)

    if not innings_list:
        print("No innings records found.")
        return

    for innings in innings_list:
        display_innings(innings)

    print("\n==============================================")
    print("             END OF MATCH SCORECARD")
    print("==============================================")


# ==================================================
# RUN SCORECARD
# ==================================================

def run_scorecard():

    match_id = input("Enter Match ID: ").strip()

    if not match_id.isdigit():
        print("Please enter a valid match ID.")
        return

    display_match_scorecard(int(match_id))


if __name__ == "__main__":
    run_scorecard()
