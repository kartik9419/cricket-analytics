
# ==================================================
# CRICKET ANALYTICS - COMPLETE TEAM ANALYSIS
# TEST, ODI, T20 AND T10
# ==================================================

from database import (
    create_team_matches_table,
    save_team_match,
    save_team_batting_scorecard
)


# ==================================================
# INPUT FUNCTIONS
# ==================================================

def get_number(question):

    while True:

        try:
            value = int(input(question))

            if value < 0:
                print("Please enter a non-negative number.")
                continue

            return value

        except ValueError:
            print("Please enter a valid whole number.")


def get_name(question):

    while True:

        name = input(question).strip()

        if name:
            return name

        print("Name cannot be empty.")


def get_yes_no(question):

    while True:

        answer = input(question).strip().lower()

        if answer in ["yes", "no"]:
            return answer

        print("Please enter yes or no.")


# ==================================================
# MAIN TEAM ANALYSIS
# ==================================================

def run_team_analysis():

    create_team_matches_table()

    print("\n====================================")
    print("          TEAM ANALYSIS")
    print("====================================")

    team = get_name("Batting team name: ")
    opponent = get_name("Opponent team name: ")

    format_name = input(
        "Format (Test/ODI/T20/T10): "
    ).strip()

    format_key = format_name.lower()

    if format_key not in ["test", "odi", "t20", "t10"]:

        print("Invalid format.")
        return

    innings_number = get_number("Team innings number: ")

    if innings_number < 1:

        print("Innings number must be at least 1.")
        return

    recorded_team_runs = 0
    recorded_team_wickets = 0
    recorded_team_balls = 0

    # ==================================================
    # TEST MATCH SESSION ANALYSIS
    # ==================================================

    if format_key == "test":

        print("\n===== TEST MATCH SESSION ANALYSIS =====")

        number_of_sessions = get_number(
            "How many sessions do you want to analyse? (1-15): "
        )

        if number_of_sessions < 1 or number_of_sessions > 15:

            print("Enter a number from 1 to 15.")
            return

        sessions = []
        used_sessions = set()

        for i in range(number_of_sessions):

            print("\n===== SESSION RECORD", i + 1, "=====")

            day = get_number("Match day (1-5): ")

            session_number = get_number(
                "Session number (1-3): "
            )

            if day < 1 or day > 5:

                print("Invalid match day.")
                return

            if session_number < 1 or session_number > 3:

                print("Invalid session number.")
                return

            session_id = (day, session_number)

            if session_id in used_sessions:

                print("This day and session have already been entered.")
                return

            used_sessions.add(session_id)

            runs = get_number("Team runs scored in this session: ")

            wickets = get_number(
                "Team wickets lost in this session: "
            )

            balls = get_number("Balls faced in this session: ")

            if wickets > 10:

                print("Wickets cannot exceed 10.")
                return

            if balls == 0 and runs > 0:

                print("Runs cannot be entered without balls faced.")
                return

            sessions.append({
                "day": day,
                "session": session_number,
                "runs": runs,
                "wickets": wickets,
                "balls": balls
            })

        recorded_team_runs = sum(
            item["runs"] for item in sessions
        )

        recorded_team_wickets = sum(
            item["wickets"] for item in sessions
        )

        recorded_team_balls = sum(
            item["balls"] for item in sessions
        )

        if recorded_team_wickets > 10:

            print("ERROR: Total wickets cannot exceed 10.")
            return

        print("\n===== TEST TEAM REPORT =====")

        print("Team:", team)
        print("Opponent:", opponent)
        print("Innings:", innings_number)

        print("Total Runs in Recorded Sessions:", recorded_team_runs)
        print("Total Wickets Lost:", recorded_team_wickets)
        print("Total Balls Faced:", recorded_team_balls)

        print("\n===== DAY AND SESSION REPORT =====")

        for day in range(1, 6):

            day_sessions = [
                item for item in sessions
                if item["day"] == day
            ]

            if not day_sessions:
                continue

            print("\nDAY", day)

            for item in sorted(
                day_sessions,
                key=lambda x: x["session"]
            ):

                run_rate = (
                    item["runs"] / item["balls"] * 6
                    if item["balls"] > 0 else 0
                )

                print("\nSession", item["session"])
                print("Runs:", item["runs"])
                print("Wickets Lost:", item["wickets"])
                print("Balls Faced:", item["balls"])
                print("Run Rate:", round(run_rate, 2))

        active_sessions = [
            item for item in sessions
            if item["balls"] > 0
        ]

        if active_sessions:

            best_session = max(
                active_sessions,
                key=lambda x: x["runs"] / x["balls"]
            )

            print("\nBest Scoring Session:")
            print("Day:", best_session["day"])
            print("Session:", best_session["session"])

        print("\nNOTE: These totals cover only the sessions entered.")

    # ==================================================
    # LIMITED OVERS TEAM ANALYSIS
    # ==================================================

    else:

        if format_key == "odi":

            phase_names = [
                "Powerplay (Overs 1-10)",
                "Middle Overs (Overs 11-40)",
                "Death Overs (Overs 41-50)"
            ]

            maximum_balls = [60, 180, 60]

        elif format_key == "t20":

            phase_names = [
                "Powerplay (Overs 1-6)",
                "Middle Overs (Overs 7-15)",
                "Death Overs (Overs 16-20)"
            ]

            maximum_balls = [36, 54, 30]

        else:

            phase_names = [
                "Powerplay (Overs 1-3)",
                "Middle Overs (Overs 4-7)",
                "Death Overs (Overs 8-10)"
            ]

            maximum_balls = [18, 24, 18]

        phases = []

        print("\n===== TEAM PHASE ANALYSIS =====")

        for i, phase_name in enumerate(phase_names):

            print("\n" + phase_name)

            runs = get_number("Team runs: ")
            wickets = get_number("Wickets lost: ")
            balls = get_number("Balls faced: ")

            if wickets > 10:

                print("Wickets cannot exceed 10.")
                return

            if balls > maximum_balls[i]:

                print("Balls exceed the maximum for this phase.")
                return

            if balls == 0 and runs > 0:

                print("Runs cannot be entered without balls faced.")
                return

            phases.append({
                "name": phase_name,
                "runs": runs,
                "wickets": wickets,
                "balls": balls
            })

        recorded_team_runs = sum(
            item["runs"] for item in phases
        )

        recorded_team_wickets = sum(
            item["wickets"] for item in phases
        )

        recorded_team_balls = sum(
            item["balls"] for item in phases
        )

        if recorded_team_wickets > 10:

            print("ERROR: Total wickets cannot exceed 10.")
            return

        print("\n===== LIMITED OVERS TEAM REPORT =====")

        print("Team:", team)
        print("Opponent:", opponent)
        print("Format:", format_name.upper())
        print("Innings:", innings_number)

        print("Total Runs:", recorded_team_runs)
        print("Total Wickets Lost:", recorded_team_wickets)
        print("Total Balls Faced:", recorded_team_balls)

        overall_run_rate = (
            recorded_team_runs / recorded_team_balls * 6
            if recorded_team_balls > 0 else 0
        )

        print("Overall Run Rate:", round(overall_run_rate, 2))

        print("\n===== PHASE-WISE TEAM REPORT =====")

        for phase in phases:

            run_rate = (
                phase["runs"] / phase["balls"] * 6
                if phase["balls"] > 0 else 0
            )

            print("\n" + phase["name"])
            print("Runs:", phase["runs"])
            print("Wickets Lost:", phase["wickets"])
            print("Balls:", phase["balls"])
            print("Run Rate:", round(run_rate, 2))

        active_phases = [
            phase for phase in phases
            if phase["balls"] > 0
        ]

        if active_phases:

            best_phase = max(
                active_phases,
                key=lambda x: x["runs"] / x["balls"]
            )

            print("\nBest Scoring Phase:", best_phase["name"])

    # ==================================================
    # TEAM BATTING SCORECARD
    # ==================================================

    print("\n====================================")
    print("       TEAM BATTING SCORECARD")
    print("====================================")

    number_of_batsmen = get_number(
        "Number of batsmen to record (1-11): "
    )

    if number_of_batsmen < 1 or number_of_batsmen > 11:

        print("Enter a number between 1 and 11.")
        return

    batsmen = []
    used_positions = set()

    for i in range(number_of_batsmen):

        print("\n===== BATSMAN", i + 1, "=====")

        name = get_name("Batsman name: ")

        position = get_number(
            "Batting position (1-11): "
        )

        if position < 1 or position > 11:

            print("Invalid batting position.")
            return

        if position in used_positions:

            print("This batting position has already been entered.")
            return

        used_positions.add(position)

        runs = get_number("Runs scored: ")
        balls = get_number("Balls faced: ")
        fours = get_number("Fours: ")
        sixes = get_number("Sixes: ")

        boundary_runs = fours * 4 + sixes * 6

        if boundary_runs > runs:

            print("Boundary runs cannot exceed batsman's total runs.")
            return

        if fours + sixes > balls:

            print("Fours and sixes cannot exceed balls faced.")
            return

        if balls == 0 and runs > 0:

            print("Runs cannot be scored without balls faced.")
            return

        not_out = get_yes_no("Is the batsman not out? (yes/no): ")

        if not_out == "yes":

            dismissal = "Not out"

        else:

            dismissal = get_name(
                "Dismissal type (Bowled/Caught/LBW/Run out/Stumped/Other): "
            )

        strike_rate = (
            runs / balls * 100
            if balls > 0 else 0
        )

        batsmen.append({
            "name": name,
            "position": position,
            "runs": runs,
            "balls": balls,
            "fours": fours,
            "sixes": sixes,
            "not_out": not_out,
            "dismissal": dismissal,
            "strike_rate": strike_rate
        })

    # ==================================================
    # EXTRAS ANALYSIS
    # ==================================================

    print("\n====================================")
    print("          EXTRAS ANALYSIS")
    print("====================================")

    wides = get_number("Wide extras: ")

    no_balls = get_number(
        "No-ball extras (include any penalty runs for no-balls): "
    )

    byes = get_number("Bye extras: ")
    leg_byes = get_number("Leg-bye extras: ")
    penalty_runs = get_number("Other penalty runs: ")

    total_extras = (
        wides
        + no_balls
        + byes
        + leg_byes
        + penalty_runs
    )

    # ==================================================
    # SCORECARD CALCULATIONS
    # ==================================================

    batsmen.sort(
        key=lambda x: x["position"]
    )

    total_batsman_runs = sum(
        item["runs"] for item in batsmen
    )

    total_batsman_balls = sum(
        item["balls"] for item in batsmen
    )

    total_fours = sum(
        item["fours"] for item in batsmen
    )

    total_sixes = sum(
        item["sixes"] for item in batsmen
    )

    total_not_outs = sum(
        1 for item in batsmen
        if item["not_out"] == "yes"
    )

    total_dismissals = len(batsmen) - total_not_outs

    team_total = total_batsman_runs + total_extras

    # ==================================================
    # TEAM SCORECARD REPORT
    # ==================================================

    print("\n====================================")
    print("          TEAM SCORECARD")
    print("====================================")

    print("Team:", team)
    print("Opponent:", opponent)
    print("Format:", format_name.upper())
    print("Innings:", innings_number)

    print("\n===== BATSMAN DETAILS =====")

    for item in batsmen:

        print("\n------------------------------------")

        print(
            item["position"],
            ".",
            item["name"],
            sep=""
        )

        print("Runs:", item["runs"])
        print("Balls:", item["balls"])
        print("Fours:", item["fours"])
        print("Sixes:", item["sixes"])
        print("Strike Rate:", round(item["strike_rate"], 2))
        print("Dismissal:", item["dismissal"])

    print("\n===== EXTRAS BREAKDOWN =====")

    print("Wides:", wides)
    print("No-balls:", no_balls)
    print("Byes:", byes)
    print("Leg-byes:", leg_byes)
    print("Penalty Runs:", penalty_runs)
    print("Total Extras:", total_extras)

    print("\n===== TEAM INNINGS TOTAL =====")

    print("Batsmen Runs:", total_batsman_runs)
    print("Extras:", total_extras)
    print("TEAM TOTAL:", team_total)
    print("Total Batsman Balls Faced:", total_batsman_balls)
    print("Total Fours:", total_fours)
    print("Total Sixes:", total_sixes)
    print("Wickets Lost:", total_dismissals)
    print("Not Outs:", total_not_outs)

    # ==================================================
    # TOP SCORER
    # ==================================================

    top_scorer = max(
        batsmen,
        key=lambda x: x["runs"]
    )

    print("\n===== TOP SCORER =====")

    print("Player:", top_scorer["name"])
    print("Runs:", top_scorer["runs"])
    print("Balls:", top_scorer["balls"])
    print("Strike Rate:", round(top_scorer["strike_rate"], 2))

    # ==================================================
    # ADVANCED BATTING PERFORMANCE RATING
    # ==================================================

    print("\n===== ADVANCED BATTING PERFORMANCE RANKING =====")

    if format_key == "test":

        reference_sr = 55
        reference_runs = 100
        reference_boundary = 40

    elif format_key == "odi":

        reference_sr = 90
        reference_runs = 75
        reference_boundary = 50

    elif format_key == "t20":

        reference_sr = 130
        reference_runs = 50
        reference_boundary = 60

    else:

        reference_sr = 150
        reference_runs = 30
        reference_boundary = 70

    for item in batsmen:

        # Runs score: maximum 40 points

        runs_score = min(
            item["runs"] / reference_runs, 1
        ) * 40

        # Strike rate score: maximum 30 points

        strike_rate_score = min(
            item["strike_rate"] / reference_sr, 1
        ) * 30

        # Boundary contribution: maximum 20 points

        boundary_runs = (
            item["fours"] * 4
            + item["sixes"] * 6
        )

        boundary_percentage = (
            boundary_runs / item["runs"] * 100
            if item["runs"] > 0 else 0
        )

        boundary_score = min(
            boundary_percentage / reference_boundary, 1
        ) * 20

        # Team contribution: maximum 10 points

        contribution_score = (
            item["runs"] / total_batsman_runs * 10
            if total_batsman_runs > 0 else 0
        )

        performance_score = (
            runs_score
            + strike_rate_score
            + boundary_score
            + contribution_score
        )

        item["performance_score"] = performance_score

        if performance_score >= 80:

            item["rating"] = "Excellent"

        elif performance_score >= 65:

            item["rating"] = "Very Good"

        elif performance_score >= 50:

            item["rating"] = "Good"

        elif performance_score >= 35:

            item["rating"] = "Average"

        else:

            item["rating"] = "Needs Improvement"

    ranked_batsmen = sorted(
        batsmen,
        key=lambda x: x["performance_score"],
        reverse=True
    )

    for rank, item in enumerate(ranked_batsmen, start=1):

        print("\nRank:", rank)
        print("Player:", item["name"])
        print("Runs:", item["runs"])
        print("Balls:", item["balls"])
        print("Strike Rate:", round(item["strike_rate"], 2))

        print(
            "Performance Score:",
            round(item["performance_score"], 2),
            "/100"
        )

        print("Rating:", item["rating"])

    # ==================================================
    # SCORE RECONCILIATION
    # ==================================================

    print("\n===== SCORE RECONCILIATION =====")

    print("Runs recorded in sessions/phases:", recorded_team_runs)
    print("Runs calculated from scorecard:", team_total)

    if recorded_team_runs == team_total:

        print("SUCCESS: Session/phase runs match the scorecard total.")

    else:

        print("NOTICE: The two totals do not match.")
        print("Check your session/phase entries and scorecard entries.")

    print(
        "\nNOTE: Batsman balls faced are not the same as team legal balls."
    )

    # ==================================================
    # PARTNERSHIP ANALYSIS
    # ==================================================

    print("\n====================================")
    print("       PARTNERSHIP ANALYSIS")
    print("====================================")

    partnership_count = get_number(
        "Number of partnerships to record (0-10): "
    )

    if partnership_count > 10:

        print("A maximum of 10 partnerships can be recorded.")
        return

    partnerships = []
    used_wickets = set()

    for i in range(partnership_count):

        print("\n===== PARTNERSHIP", i + 1, "=====")

        wicket_number = get_number(
            "Wicket number (1-10): "
        )

        if wicket_number < 1 or wicket_number > 10:

            print("Wicket number must be between 1 and 10.")
            return

        if wicket_number in used_wickets:

            print("This wicket number has already been entered.")
            return

        used_wickets.add(wicket_number)

        batsman1 = get_name("First batsman name: ")
        batsman2 = get_name("Second batsman name: ")

        runs = get_number("Partnership runs: ")
        balls = get_number("Partnership balls: ")

        if balls == 0 and runs > 0:

            print("Partnership runs cannot be entered with zero balls.")
            return

        run_rate = (
            runs / balls * 6
            if balls > 0 else 0
        )

        partnerships.append({
            "wicket": wicket_number,
            "batsman1": batsman1,
            "batsman2": batsman2,
            "runs": runs,
            "balls": balls,
            "run_rate": run_rate
        })

    # ==================================================
    # PARTNERSHIP REPORT
    # ==================================================

    if partnerships:

        partnerships.sort(
            key=lambda x: x["wicket"]
        )

        total_partnership_runs = sum(
            item["runs"] for item in partnerships
        )

        total_partnership_balls = sum(
            item["balls"] for item in partnerships
        )

        average_partnership = (
            total_partnership_runs / len(partnerships)
        )

        highest_partnership = max(
            partnerships,
            key=lambda x: x["runs"]
        )

        overall_partnership_run_rate = (
            total_partnership_runs
            / total_partnership_balls * 6
            if total_partnership_balls > 0 else 0
        )

        print("\n====================================")
        print("       PARTNERSHIP REPORT")
        print("====================================")

        print("Team:", team)
        print("Opponent:", opponent)
        print("Format:", format_name.upper())
        print("Innings:", innings_number)

        for item in partnerships:

            print("\n------------------------------------")

            print("Partnership ending at wicket:", item["wicket"])
            print("Batsman 1:", item["batsman1"])
            print("Batsman 2:", item["batsman2"])
            print("Partnership Runs:", item["runs"])
            print("Partnership Balls:", item["balls"])

            print(
                "Partnership Run Rate:",
                round(item["run_rate"], 2)
            )

        print("\n===== PARTNERSHIP SUMMARY =====")

        print("Recorded Partnerships:", len(partnerships))
        print("Total Partnership Runs:", total_partnership_runs)
        print("Total Partnership Balls:", total_partnership_balls)

        print(
            "Average Partnership Runs:",
            round(average_partnership, 2)
        )

        print(
            "Overall Partnership Run Rate:",
            round(overall_partnership_run_rate, 2)
        )

        print("\n===== HIGHEST PARTNERSHIP =====")

        print("Wicket:", highest_partnership["wicket"])
        print("Batsman 1:", highest_partnership["batsman1"])
        print("Batsman 2:", highest_partnership["batsman2"])
        print("Runs:", highest_partnership["runs"])
        print("Balls:", highest_partnership["balls"])

        if total_partnership_runs > team_total:

            print("\nWARNING: Partnership runs exceed team total.")
            print("Please check your partnership entries.")

    else:

        print("\nNo partnership data entered.")

    # ==================================================
    # SAVE TEAM MATCH AND BATTING SCORECARD
    # ==================================================

    match_id = save_team_match(
        team,
        opponent,
        format_name.upper(),
        innings_number,
        team_total,
        total_dismissals,
        recorded_team_balls
    )

    save_team_batting_scorecard(
        match_id,
        innings_number,
        batsmen
    )

    # ==================================================
    # COMPLETION
    # ==================================================

    print("\n====================================")
    print("       TEAM ANALYSIS COMPLETE")
    print("====================================")
