
from datetime import date

from database import get_connection


# ==================================================
# INPUT HELPERS
# ==================================================

def get_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Please enter a value.")


def get_int(prompt, minimum=0, maximum=None):
    while True:
        try:
            value = int(input(prompt))

            if value < minimum:
                print(f"Enter a number of at least {minimum}.")
                continue

            if maximum is not None and value > maximum:
                print(f"Enter a number no greater than {maximum}.")
                continue

            return value

        except ValueError:
            print("Please enter a valid whole number.")


def get_choice(prompt, choices):
    choices = [choice.lower() for choice in choices]

    while True:
        value = input(prompt).strip().lower()

        if value in choices:
            return value

        print("Choose from:", ", ".join(choices))


def get_yes_no(prompt):
    while True:
        value = input(prompt).strip().lower()

        if value in ("yes", "y"):
            return True

        if value in ("no", "n"):
            return False

        print("Enter yes or no.")


# ==================================================
# MATCH CREATION
# ==================================================

def create_scoring_match():

    print("\n========== CREATE NEW MATCH ==========")

    team1 = get_text("Team 1: ")
    team2 = get_text("Team 2: ")

    while team2.lower() == team1.lower():
        print("The two teams must be different.")
        team2 = get_text("Team 2: ")

    format_name = get_choice(
        "Format (Test/ODI/T20/T10): ",
        ["test", "odi", "t20", "t10"]
    )

    venue = input("Venue (optional): ").strip()

    match_date = input(
        f"Match date (YYYY-MM-DD, Enter for {date.today()}): "
    ).strip()

    if not match_date:
        match_date = str(date.today())

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO scoring_matches
        (team1, team2, format, venue, match_date, status)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        team1,
        team2,
        format_name.upper(),
        venue,
        match_date,
        "in_progress"
    ))

    match_id = cursor.lastrowid

    conn.commit()
    conn.close()

    print("\nMatch created successfully.")
    print("Match ID:", match_id)

    return match_id, team1, team2, format_name.upper()


# ==================================================
# INNINGS SETUP
# ==================================================

def setup_innings(match_id, innings_number, team1, team2, format_name):

    print("\n========== INNINGS SETUP ==========")

    if innings_number % 2 == 1:
        batting_team = team1
        bowling_team = team2
    else:
        batting_team = team2
        bowling_team = team1

    print("Batting team:", batting_team)
    print("Bowling team:", bowling_team)

    if format_name == "TEST":
        max_overs = 0
        print("Test match: no fixed over limit.")

    else:
        default_overs = {
            "ODI": 50,
            "T20": 20,
            "T10": 10
        }

        max_overs = get_int(
            f"Maximum overs (default {default_overs[format_name]}): ",
            1,
            300
        )

    striker = get_text("Opening batsman (striker): ")
    non_striker = get_text("Opening batsman (non-striker): ")

    while non_striker.lower() == striker.lower():
        print("Enter two different batsmen.")
        non_striker = get_text("Opening batsman (non-striker): ")

    bowler = get_text("Opening bowler: ")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO scoring_innings
        (match_id, innings_number, batting_team, bowling_team,
         total_runs, wickets, legal_balls, extras, status)
        VALUES (?, ?, ?, ?, 0, 0, 0, 0, 'in_progress')
    """, (
        match_id,
        innings_number,
        batting_team,
        bowling_team
    ))

    innings_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return {
        "innings_id": innings_id,
        "batting_team": batting_team,
        "bowling_team": bowling_team,
        "striker": striker,
        "non_striker": non_striker,
        "bowler": bowler,
        "max_overs": max_overs,
        "runs": 0,
        "wickets": 0,
        "legal_balls": 0,
        "delivery_number": 0,
        "over_number": 1,
        "over_runs": 0,
        "over_wickets": 0
    }


# ==================================================
# SCORE DISPLAY
# ==================================================

def show_score(state):

    overs = (
        f"{state['legal_balls'] // 6}."
        f"{state['legal_balls'] % 6}"
    )

    print("\n----------------------------------")

    print(
        f"{state['batting_team']}: "
        f"{state['runs']}/{state['wickets']}"
    )

    print("Overs:", overs)

    run_rate = (
        state["runs"] / (state["legal_balls"] / 6)
        if state["legal_balls"] else 0
    )

    print("Run rate:", round(run_rate, 2))

    print("Striker:", state["striker"])
    print("Non-striker:", state["non_striker"])
    print("Bowler:", state["bowler"])

    print("----------------------------------")


# ==================================================
# GET DELIVERY INPUT
# ==================================================

def get_delivery_input():

    print("\n========== BALL INPUT ==========")

    print("Enter one of the following:")
    print("0, 1, 2, 3, 4, 5, 6")
    print("WD = Wide")
    print("NB = No-ball")
    print("B  = Bye")
    print("LB = Leg bye")
    print("P  = Penalty")
    print("W  = Wicket")

    while True:

        value = input("\nEnter delivery result: ").strip().upper()

        if value in ["0", "1", "2", "3", "4", "5", "6"]:
            return {
                "batter_runs": int(value),
                "extras_type": "none",
                "extras_runs": 0,
                "is_legal": True,
                "is_wicket": False,
                "wicket_type": None,
                "dismissed_batter": None
            }

        if value == "WD":

            extras_runs = get_int(
                "Total wide extras (minimum 1): ",
                1
            )

            return {
                "batter_runs": 0,
                "extras_type": "wide",
                "extras_runs": extras_runs,
                "is_legal": False,
                "is_wicket": False,
                "wicket_type": None,
                "dismissed_batter": None
            }

        if value == "NB":

            batter_runs = get_int(
                "Runs scored by batsman: ",
                0,
                6
            )

            extras_runs = get_int(
                "Total no-ball extras (minimum 1): ",
                1
            )

            return {
                "batter_runs": batter_runs,
                "extras_type": "no_ball",
                "extras_runs": extras_runs,
                "is_legal": False,
                "is_wicket": False,
                "wicket_type": None,
                "dismissed_batter": None
            }

        if value == "B":

            extras_runs = get_int("Bye runs: ", 1)

            return {
                "batter_runs": 0,
                "extras_type": "bye",
                "extras_runs": extras_runs,
                "is_legal": True,
                "is_wicket": False,
                "wicket_type": None,
                "dismissed_batter": None
            }

        if value == "LB":

            extras_runs = get_int("Leg-bye runs: ", 1)

            return {
                "batter_runs": 0,
                "extras_type": "leg_bye",
                "extras_runs": extras_runs,
                "is_legal": True,
                "is_wicket": False,
                "wicket_type": None,
                "dismissed_batter": None
            }

        if value == "P":

            extras_runs = get_int("Penalty runs: ", 1)

            return {
                "batter_runs": 0,
                "extras_type": "penalty",
                "extras_runs": extras_runs,
                "is_legal": True,
                "is_wicket": False,
                "wicket_type": None,
                "dismissed_batter": None
            }

        if value == "W":

            wicket_type = get_choice(
                "Wicket type (bowled/caught/lbw/stumped/run_out/"
                "hit_wicket/retired_out/obstructing_field): ",
                [
                    "bowled",
                    "caught",
                    "lbw",
                    "stumped",
                    "run_out",
                    "hit_wicket",
                    "retired_out",
                    "obstructing_field"
                ]
            )

            return {
                "batter_runs": 0,
                "extras_type": "none",
                "extras_runs": 0,
                "is_legal": True,
                "is_wicket": True,
                "wicket_type": wicket_type,
                "dismissed_batter": None
            }

        print("Invalid input. Enter 0-6, WD, NB, B, LB, P or W.")


# ==================================================
# RECORD ONE DELIVERY
# ==================================================

def record_delivery(state):

    print("\n========== RECORD DELIVERY ==========")

    show_score(state)

    delivery = get_delivery_input()

    batter_runs = delivery["batter_runs"]
    extras_type = delivery["extras_type"]
    extras_runs = delivery["extras_runs"]
    is_legal = delivery["is_legal"]
    is_wicket = delivery["is_wicket"]
    wicket_type = delivery["wicket_type"]

    dismissed_batter = None
    dismissed_choice = None

    if is_wicket:

        print("\nBatsmen:")
        print("Striker:", state["striker"])
        print("Non-striker:", state["non_striker"])

        dismissed_choice = get_choice(
            "Dismissed batter (striker/non_striker): ",
            ["striker", "non_striker"]
        )

        dismissed_batter = (
            state["striker"]
            if dismissed_choice == "striker"
            else state["non_striker"]
        )

        if wicket_type in (
            "bowled",
            "caught",
            "lbw",
            "stumped",
            "hit_wicket"
        ) and dismissed_choice != "striker":

            print("This dismissal type requires the striker.")
            print("Delivery was not saved. Please enter it again.")
            return

    total_runs = batter_runs + extras_runs

    # ------------------------------------------
    # SAVE DELIVERY
    # ------------------------------------------

    conn = get_connection()
    cursor = conn.cursor()

    next_delivery_number = state["delivery_number"] + 1

    cursor.execute("""
        INSERT INTO scoring_deliveries (
            innings_id, over_number, delivery_number,
            striker, non_striker, bowler,
            batter_runs, extras_type, extras_runs,
            total_runs, is_legal, is_wicket,
            wicket_type, dismissed_batter
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        state["innings_id"],
        state["over_number"],
        next_delivery_number,
        state["striker"],
        state["non_striker"],
        state["bowler"],
        batter_runs,
        extras_type,
        extras_runs,
        total_runs,
        int(is_legal),
        int(is_wicket),
        wicket_type,
        dismissed_batter
    ))

    state["runs"] += total_runs
    state["over_runs"] += total_runs

    if extras_type != "none":
        cursor.execute("""
            UPDATE scoring_innings
            SET extras = extras + ?
            WHERE id = ?
        """, (extras_runs, state["innings_id"]))

    if is_legal:
        state["legal_balls"] += 1

    if is_wicket:
        state["wickets"] += 1
        state["over_wickets"] += 1

    cursor.execute("""
        UPDATE scoring_innings
        SET total_runs = ?, wickets = ?, legal_balls = ?
        WHERE id = ?
    """, (
        state["runs"],
        state["wickets"],
        state["legal_balls"],
        state["innings_id"]
    ))

    conn.commit()
    conn.close()

    state["delivery_number"] = next_delivery_number

    # ------------------------------------------
    # STRIKE ROTATION
    # ------------------------------------------

    if total_runs % 2 == 1:
        state["striker"], state["non_striker"] = (
            state["non_striker"],
            state["striker"]
        )

    # ------------------------------------------
    # REPLACE DISMISSED BATTER
    # ------------------------------------------

    if is_wicket and state["wickets"] < 10:

        new_batter = get_text("Enter incoming batsman: ")

        if dismissed_choice == "striker":
            state["striker"] = new_batter
        else:
            state["non_striker"] = new_batter

    # ------------------------------------------
    # END OF OVER
    # ------------------------------------------

    if is_legal and state["legal_balls"] % 6 == 0:

        print("\n========== END OF OVER ==========")
        print("Over runs:", state["over_runs"])
        print("Wickets in over:", state["over_wickets"])

        state["striker"], state["non_striker"] = (
            state["non_striker"],
            state["striker"]
        )

        state["over_number"] += 1
        state["delivery_number"] = 0
        state["over_runs"] = 0
        state["over_wickets"] = 0

        if state["wickets"] < 10:
            state["bowler"] = get_text("Enter next over bowler: ")

    print("\nDelivery saved successfully.")

    show_score(state)


# ==================================================
# FINISH INNINGS
# ==================================================

def finish_innings(state):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE scoring_innings
        SET status = 'completed'
        WHERE id = ?
    """, (state["innings_id"],))

    conn.commit()
    conn.close()

    print("\n========== INNINGS COMPLETED ==========")

    print(
        f"{state['batting_team']}: "
        f"{state['runs']}/{state['wickets']}"
    )

    print(
        f"Overs: {state['legal_balls'] // 6}."
        f"{state['legal_balls'] % 6}"
    )


# ==================================================
# LIVE SCORING LOOP
# ==================================================

def run_innings(state):

    while True:

        if state["wickets"] >= 10:
            print("\nAll out!")
            break

        if (
            state["max_overs"] > 0
            and state["legal_balls"] >= state["max_overs"] * 6
        ):
            print("\nOver limit reached.")
            break

        print("\n1. Record next delivery")
        print("2. Change bowler")
        print("3. Finish innings")

        choice = get_choice(
            "Choose option (1/2/3): ",
            ["1", "2", "3"]
        )

        if choice == "1":
            record_delivery(state)

        elif choice == "2":
            state["bowler"] = get_text("Enter new bowler: ")

        elif choice == "3":

            if get_yes_no("Are you sure you want to finish? (yes/no): "):
                break

        show_score(state)

    finish_innings(state)


# ==================================================
# MATCH SCORING
# ==================================================

def run_scoring():

    print("\n===================================")
    print("          LIVE MATCH SCORING")
    print("===================================")

    match_id, team1, team2, format_name = create_scoring_match()

    if format_name == "TEST":
        max_innings = 4
    else:
        max_innings = 2

    innings_number = 1

    while innings_number <= max_innings:

        print(f"\n========== INNINGS {innings_number} ==========")

        state = setup_innings(
            match_id,
            innings_number,
            team1,
            team2,
            format_name
        )

        run_innings(state)

        if innings_number < max_innings:

            if not get_yes_no("Start next innings? (yes/no): "):
                break

        innings_number += 1

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE scoring_matches
        SET status = 'completed'
        WHERE id = ?
    """, (match_id,))

    conn.commit()
    conn.close()

    print("\nMatch scoring session finished.")
    print("Match ID:", match_id)


if __name__ == "__main__":
    run_scoring()
