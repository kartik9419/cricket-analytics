
# ==========================================
# CRICKET ANALYTICS - INDIVIDUAL BATTING
# SUPPORTS TEST, ODI, T20 AND T10
# ==========================================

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


def get_yes_no(question):
    while True:
        answer = input(question).strip().lower()
        if answer in ["yes", "no"]:
            return answer
        print("Please enter yes or no.")


def run_batting():

    print("\n===== INDIVIDUAL BATTING ANALYSIS =====")

    name = input("Player name: ").strip()
    team = input("Team: ").strip()
    format_name = input("Format (Test/ODI/T20/T10): ").strip()
    format_key = format_name.lower()

    if format_key not in ["test", "odi", "t20", "t10"]:
        print("Invalid format.")
        return

    position = get_number("Batting position (1-11): ")

    if position < 1 or position > 11:
        print("Invalid batting position.")
        return

    if position <= 2:
        role = "Opening Batsman"
    elif position <= 5:
        role = "Middle Order Batsman"
    else:
        role = "Lower Order Batsman"

    matches = get_number("Matches played: ")
    innings = get_number("Number of innings: ")

    if matches == 0 and innings > 0:
        print("Innings cannot be greater than zero matches.")
        return

    if format_key == "test" and innings > matches * 2:
        print("Test innings cannot exceed twice the matches.")
        return

    if format_key != "test" and innings > matches:
        print("Limited-overs innings cannot exceed matches.")
        return

    scores = []
    balls_list = []
    not_outs = []

    total_fours = 0
    total_sixes = 0
    total_singles = 0
    total_doubles = 0
    total_triples = 0
    total_other_runs = 0
    total_dot_balls = 0

    print("\nEnter statistics for each innings.")

    for i in range(innings):

        print("\n===== INNINGS", i + 1, "=====")

        runs = get_number("Runs scored: ")
        balls = get_number("Balls faced: ")
        not_out = get_yes_no("Not out? (yes/no): ")

        fours = get_number("Fours: ")
        sixes = get_number("Sixes: ")
        singles = get_number("Singles: ")
        doubles = get_number("Doubles: ")
        triples = get_number("Triples: ")

        other_runs = get_number(
            "Other runs scored by batsman (running/overthrows): "
        )

        dot_balls = get_number("Dot balls: ")

        boundary_runs = fours * 4 + sixes * 6

        classified_runs = (
            boundary_runs
            + singles
            + (doubles * 2)
            + (triples * 3)
            + other_runs
        )

        if classified_runs != runs:
            print("ERROR: Scoring shot runs do not equal innings runs.")
            print("Expected runs:", runs)
            print("Calculated runs:", classified_runs)
            return

        if dot_balls > balls:
            print("ERROR: Dot balls cannot exceed balls faced.")
            return

        scoring_deliveries = (
            fours + sixes + singles + doubles + triples
        )

        if scoring_deliveries + dot_balls > balls:
            print("ERROR: Scoring deliveries and dot balls exceed balls faced.")
            return

        if balls == 0 and runs > 0:
            print("ERROR: A player cannot score runs without facing a ball.")
            return

        scores.append(runs)
        balls_list.append(balls)
        not_outs.append(1 if not_out == "yes" else 0)

        total_fours += fours
        total_sixes += sixes
        total_singles += singles
        total_doubles += doubles
        total_triples += triples
        total_other_runs += other_runs
        total_dot_balls += dot_balls

    # OVERALL CALCULATIONS

    total_runs = sum(scores)
    total_balls = sum(balls_list)
    total_not_outs = sum(not_outs)

    dismissals = innings - total_not_outs

    average = (
        total_runs / dismissals
        if dismissals > 0 else 0
    )

    strike_rate = (
        total_runs / total_balls * 100
        if total_balls > 0 else 0
    )

    highest_score = max(scores, default=0)

    fours_runs = total_fours * 4
    sixes_runs = total_sixes * 6
    boundary_runs = fours_runs + sixes_runs

    boundary_percentage = (
        boundary_runs / total_runs * 100
        if total_runs > 0 else 0
    )

    dot_percentage = (
        total_dot_balls / total_balls * 100
        if total_balls > 0 else 0
    )

    singles_runs = total_singles
    doubles_runs = total_doubles * 2
    triples_runs = total_triples * 3

    rotation_runs = (
        singles_runs + doubles_runs + triples_runs
    )

    rotation_percentage = (
        rotation_runs / total_runs * 100
        if total_runs > 0 else 0
    )

    sixes_per_innings = (
        total_sixes / innings if innings > 0 else 0
    )

    fifties = sum(1 for score in scores if 50 <= score < 100)
    hundreds = sum(1 for score in scores if score >= 100)
    thirties = sum(1 for score in scores if score >= 30)
    low_scores = sum(1 for score in scores if score < 10)

    consistency = (
        thirties / innings * 100
        if innings > 0 else 0
    )

    runs_per_innings = (
        total_runs / innings
        if innings > 0 else 0
    )

    # FORMAT-SPECIFIC REFERENCE STRIKE RATES
    # These are provisional prototype benchmarks.

    if format_key == "test":
        reference_sr = 55
    elif format_key == "odi":
        reference_sr = 90
    elif format_key == "t20":
        reference_sr = 130
    else:
        reference_sr = 150

    # PROTOTYPE PERFORMANCE SCORE

    performance_score = (
        average * 0.30
        + (strike_rate / max(reference_sr, 1) * 25)
        + consistency * 0.25
        + min((fifties + hundreds * 2) * 2, 20)
    )

    performance_score = min(performance_score, 100)

    if performance_score >= 80:
        category = "Excellent"
    elif performance_score >= 65:
        category = "Good"
    elif performance_score >= 45:
        category = "Average"
    else:
        category = "Needs Improvement"

    # BATTING REPORT

    print("\n====================================")
    print("         BATTING REPORT")
    print("====================================")

    print("Player:", name)
    print("Team:", team)
    print("Format:", format_name.upper())
    print("Batting Position:", position)
    print("Batting Role:", role)
    print("Matches:", matches)
    print("Innings:", innings)

    print("\n===== CORE BATTING STATISTICS =====")

    print("Total Runs:", total_runs)
    print("Total Balls:", total_balls)
    print("Batting Average:", round(average, 2))
    print("Strike Rate:", round(strike_rate, 2))
    print("Highest Score:", highest_score)
    print("Not Outs:", total_not_outs)

    print("\n===== BOUNDARY ANALYSIS =====")

    print("Fours:", total_fours)
    print("Runs from Fours:", fours_runs)
    print("Sixes:", total_sixes)
    print("Runs from Sixes:", sixes_runs)
    print("Total Boundary Runs:", boundary_runs)
    print("Boundary Percentage:", round(boundary_percentage, 2), "%")
    print("Sixes Per Innings:", round(sixes_per_innings, 2))

    print("\n===== STRIKE ROTATION ANALYSIS =====")

    print("Singles:", total_singles)
    print("Doubles:", total_doubles)
    print("Triples:", total_triples)
    print("Other Runs:", total_other_runs)
    print("Runs from Singles:", singles_runs)
    print("Runs from Doubles:", doubles_runs)
    print("Runs from Triples:", triples_runs)
    print("Strike Rotation Runs:", rotation_runs)
    print("Strike Rotation Percentage:", round(rotation_percentage, 2), "%")

    print("\n===== DOT BALL ANALYSIS =====")

    print("Dot Balls:", total_dot_balls)
    print("Dot Ball Percentage:", round(dot_percentage, 2), "%")

    print("\n===== CONSISTENCY ANALYSIS =====")

    print("30+ Scores:", thirties)
    print("Fifties:", fifties)
    print("Hundreds:", hundreds)
    print("Low Scores (Below 10):", low_scores)
    print("Average Runs Per Innings:", round(runs_per_innings, 2))
    print("Consistency Percentage:", round(consistency, 2), "%")

    # SCOUTING REPORT

    print("\n===== PLAYER SCOUTING REPORT =====")

    if average >= 40:
        print("Strength: Strong batting average")
    else:
        print("Area to improve: Batting average")

    if strike_rate >= reference_sr:
        print("Strength: Good scoring speed for this format")
    else:
        print("Area to improve: Scoring speed")

    if boundary_percentage >= 40:
        print("Strength: High boundary contribution")
    elif boundary_percentage >= 25:
        print("Strength: Good boundary contribution")
    else:
        print("Area to improve: Boundary scoring")

    if rotation_percentage >= 20:
        print("Strength: Good running between the wickets")
    else:
        print("Area to improve: Strike rotation")

    if dot_percentage <= 20:
        print("Strength: Low dot-ball percentage")
    else:
        print("Area to improve: Dot-ball reduction")

    if low_scores >= 3:
        print("Concern: Frequent low scores")

    print("\n===== PERFORMANCE SUMMARY =====")

    print("Performance Score:", round(performance_score, 2), "/100")
    print("Performance Category:", category)

    print("\n===== BATTING ANALYSIS COMPLETE =====")
