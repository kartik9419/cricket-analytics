
# ============================================================
# CRICKET ANALYTICS
# BOWLING ANALYSIS 2.4
# MATCH-WISE CAREER DATABASE INTEGRATION
# ============================================================

from database import save_bowling_performance
from datetime import datetime


# ============================================================
# INPUT HELPERS
# ============================================================

def get_text(prompt):
    while True:
        value = input(prompt).strip()

        if value:
            return value

        print("Please enter a value.")


def get_optional_text(prompt):
    return input(prompt).strip()


def get_int(prompt, minimum=0, maximum=None):
    while True:
        try:
            value = int(input(prompt))

            if value < minimum:
                print(f"Enter a value of at least {minimum}.")
                continue

            if maximum is not None and value > maximum:
                print(f"Enter a value no greater than {maximum}.")
                continue

            return value

        except ValueError:
            print("Enter a valid whole number.")


def get_yes_no(prompt):
    while True:
        answer = input(prompt).strip().lower()

        if answer in ["yes", "y"]:
            return True

        if answer in ["no", "n"]:
            return False

        print("Enter yes or no.")


def print_line():
    print("-" * 65)


def validate_date(date_text):
    if not date_text:
        return True

    try:
        datetime.strptime(date_text, "%Y-%m-%d")
        return True

    except ValueError:
        return False


# ============================================================
# FORMAT SELECTION
# ============================================================

def get_format():

    print("\nSELECT MATCH FORMAT")
    print("1. Test")
    print("2. ODI")
    print("3. T20")
    print("4. T10")

    formats = {
        "1": "TEST",
        "2": "ODI",
        "3": "T20",
        "4": "T10",
        "TEST": "TEST",
        "ODI": "ODI",
        "T20": "T20",
        "T10": "T10"
    }

    while True:

        choice = input("Choose format: ").strip().upper()

        if choice in formats:
            return formats[choice]

        print("Invalid format. Enter 1, 2, 3, 4, Test, ODI, T20 or T10.")


# ============================================================
# INNINGS-WISE PERFORMANCE
# ============================================================

def get_innings_performance(
    total_innings,
    total_runs,
    total_wickets,
    format_name
):

    print("\n========== INNINGS-WISE BOWLING RECORD ==========")

    innings_records = []

    # Limited-overs formats have one bowling innings.

    if format_name in ["ODI", "T20", "T10"]:

        innings_records.append({
            "innings": 1,
            "runs": total_runs,
            "wickets": total_wickets
        })

        print("\nInnings-wise figures calculated automatically.")
        print("Runs conceded:", total_runs)
        print("Wickets taken:", total_wickets)

    # Test cricket can have two bowling innings.

    else:

        print("Enter bowling figures for each Test innings.")

        for i in range(1, total_innings + 1):

            print(f"\n--- Bowling Innings {i} ---")

            runs = get_int("Runs conceded in this innings: ")

            wickets = get_int(
                "Wickets taken in this innings: ",
                0,
                10
            )

            innings_records.append({
                "innings": i,
                "runs": runs,
                "wickets": wickets
            })

        recorded_runs = sum(
            item["runs"] for item in innings_records
        )

        recorded_wickets = sum(
            item["wickets"] for item in innings_records
        )

        if recorded_runs != total_runs:

            print("\nERROR: Innings runs do not match overall runs.")
            print("Entered runs:", recorded_runs)
            print("Overall runs:", total_runs)

            return None

        if recorded_wickets != total_wickets:

            print("\nERROR: Innings wickets do not match overall wickets.")
            print("Entered wickets:", recorded_wickets)
            print("Overall wickets:", total_wickets)

            return None

    best_innings = max(
        innings_records,
        key=lambda item: (item["wickets"], -item["runs"])
    )

    four_wicket_hauls = sum(
        1 for item in innings_records
        if item["wickets"] == 4
    )

    five_wicket_hauls = sum(
        1 for item in innings_records
        if item["wickets"] >= 5
    )

    return {
        "records": innings_records,
        "best_wickets": best_innings["wickets"],
        "best_runs": best_innings["runs"],
        "four_wicket_hauls": four_wicket_hauls,
        "five_wicket_hauls": five_wicket_hauls
    }


# ============================================================
# PHASE ANALYSIS 2.4
# ZERO-BALL PHASES SKIP ALL REMAINING QUESTIONS
# ============================================================

def get_phase_statistics(format_name):

    phases = {}

    if format_name == "TEST":

        print("\nTest cricket does not use limited-overs phases.")

        return phases

    print("\n========== PHASE-WISE BOWLING ==========")

    if format_name == "ODI":

        phase_names = [
            "Powerplay (Overs 1-10)",
            "Middle Overs (Overs 11-40)",
            "Death Overs (Overs 41-50)"
        ]

    elif format_name == "T20":

        phase_names = [
            "Powerplay (Overs 1-6)",
            "Middle Overs (Overs 7-15)",
            "Death Overs (Overs 16-20)"
        ]

    else:

        phase_names = [
            "Powerplay (Overs 1-3)",
            "Middle Overs (Overs 4-7)",
            "Death Overs (Overs 8-10)"
        ]

    for phase in phase_names:

        print("\n", phase)

        balls = get_int("Legal balls bowled: ")

        # NEW IMPROVEMENT:
        # If zero balls are entered, skip every other question.

        if balls == 0:

            print("No legal deliveries in this phase.")
            print("All remaining phase statistics set to 0 automatically.")

            phases[phase] = {
                "balls": 0,
                "runs": 0,
                "wickets": 0,
                "dots": 0,
                "fours": 0,
                "sixes": 0
            }

            continue

        runs = get_int("Runs conceded: ")

        wickets = get_int("Wickets taken: ")

        dots = get_int(
            "Dot balls: ",
            0,
            balls
        )

        fours = get_int("Fours conceded: ")

        sixes = get_int("Sixes conceded: ")

        if fours + sixes > balls:

            print("Boundary balls cannot exceed legal balls.")
            return None

        if fours * 4 + sixes * 6 > runs:

            print("Boundary runs cannot exceed runs conceded.")
            return None

        phases[phase] = {
            "balls": balls,
            "runs": runs,
            "wickets": wickets,
            "dots": dots,
            "fours": fours,
            "sixes": sixes
        }

    return phases


# ============================================================
# BOWLING RATING
# ============================================================

def calculate_rating(
    economy,
    average,
    strike_rate,
    dot_percentage,
    wickets,
    format_name
):

    rating = 50

    economy_targets = {
        "TEST": 3.0,
        "ODI": 5.0,
        "T20": 8.0,
        "T10": 10.0
    }

    target = economy_targets[format_name]

    if economy <= target:
        rating += 20

    elif economy <= target + 1:
        rating += 10

    elif economy > target + 3:
        rating -= 15

    if average > 0:

        if average <= 20:
            rating += 15

        elif average <= 25:
            rating += 10

        elif average > 40:
            rating -= 10

    if strike_rate > 0:

        if strike_rate <= 15:
            rating += 10

        elif strike_rate <= 20:
            rating += 5

        elif strike_rate > 30:
            rating -= 10

    if dot_percentage >= 45:
        rating += 10

    elif dot_percentage >= 35:
        rating += 5

    elif dot_percentage < 20:
        rating -= 10

    if wickets >= 5:
        rating += 10

    elif wickets >= 3:
        rating += 5

    return max(0, min(100, round(rating)))


# ============================================================
# PHASE REPORT
# ============================================================

def display_phase_report(phases):

    if not phases:
        return

    print("\n========== PHASE PERFORMANCE ==========")

    for phase, stats in phases.items():

        balls = stats["balls"]
        runs = stats["runs"]
        wickets = stats["wickets"]

        economy = runs / balls * 6 if balls else 0

        average = runs / wickets if wickets else 0

        dot_percentage = (
            stats["dots"] / balls * 100 if balls else 0
        )

        print("\n", phase)
        print_line()

        print("Balls:", balls)
        print("Runs conceded:", runs)
        print("Wickets:", wickets)
        print("Economy:", round(economy, 2))

        print(
            "Bowling average:",
            round(average, 2) if wickets else "N/A"
        )

        print("Dot-ball percentage:", round(dot_percentage, 2))
        print("Fours conceded:", stats["fours"])
        print("Sixes conceded:", stats["sixes"])


# ============================================================
# WICKET ANALYSIS
# ============================================================

def get_wicket_analysis(total_wickets):

    print("\n========== WICKET BREAKDOWN ==========")

    print("Enter wickets credited to the bowler.")
    print("Run outs and other non-bowler dismissals are separate.")

    types = [
        "Bowled",
        "Caught",
        "LBW",
        "Stumped",
        "Hit wicket",
        "Caught and bowled",
        "Other bowler-credited dismissals"
    ]

    wickets = {}

    for dismissal in types:

        wickets[dismissal] = get_int(
            dismissal + ": "
        )

    total = sum(wickets.values())

    if total != total_wickets:

        print("\nWicket breakdown does not match total wickets.")
        print("Entered breakdown:", total)
        print("Overall wickets:", total_wickets)

        return None

    run_outs = get_int(
        "Run outs (not credited to bowler): "
    )

    other_non_bowler = get_int(
        "Other non-bowler dismissals (optional): "
    )

    return {
        "types": wickets,
        "run_outs": run_outs,
        "other_non_bowler": other_non_bowler
    }


# ============================================================
# SCOUTING REPORT
# ============================================================

def generate_scouting_report(
    economy,
    average,
    strike_rate,
    dot_percentage,
    boundary_runs,
    runs,
    wickets,
    format_name
):

    strengths = []
    weaknesses = []
    recommendations = []

    economy_targets = {
        "TEST": 3.0,
        "ODI": 5.0,
        "T20": 8.0,
        "T10": 10.0
    }

    if economy <= economy_targets[format_name]:

        strengths.append("Good economy rate.")

    else:

        weaknesses.append("Economy rate needs improvement.")

        recommendations.append(
            "Work on line, length and run control."
        )

    if average > 0 and average <= 25:

        strengths.append("Good wicket-taking average.")

    elif average > 40:

        weaknesses.append("High bowling average.")

        recommendations.append(
            "Improve wicket-taking consistency."
        )

    if strike_rate > 0 and strike_rate <= 20:

        strengths.append("Good wicket-taking frequency.")

    elif strike_rate > 30:

        weaknesses.append("Wickets are coming too slowly.")

        recommendations.append(
            "Develop variations and attacking plans."
        )

    if dot_percentage >= 40:

        strengths.append("Good dot-ball percentage.")

    elif dot_percentage < 25:

        weaknesses.append("Low dot-ball percentage.")

        recommendations.append(
            "Improve accuracy and pressure building."
        )

    boundary_percentage = (
        boundary_runs / runs * 100 if runs else 0
    )

    if boundary_percentage <= 30:

        strengths.append("Controls boundary scoring well.")

    elif runs > 0:

        weaknesses.append("Too many boundary runs conceded.")

        recommendations.append(
            "Improve boundary protection and execution."
        )

    if wickets >= 5:

        strengths.append("Excellent wicket-taking output.")

    if not strengths:

        strengths.append(
            "Continue building consistent performances."
        )

    if not weaknesses:

        weaknesses.append(
            "No major statistical weakness identified."
        )

    if not recommendations:

        recommendations.append(
            "Maintain current performance and continue monitoring."
        )

    print("\n========== BOWLING SCOUTING REPORT ==========")

    print("\nSTRENGTHS")

    for item in strengths:
        print("+", item)

    print("\nWEAKNESSES")

    for item in weaknesses:
        print("-", item)

    print("\nRECOMMENDATIONS")

    for item in recommendations:
        print("*", item)


# ============================================================
# SAVE PERFORMANCE TO CAREER DATABASE
# ============================================================

def save_to_career_database(
    name,
    team,
    format_name,
    opponent,
    match_date,
    overs,
    additional_balls,
    runs,
    wickets,
    maidens,
    dots,
    fours,
    sixes,
    innings_performance
):

    print("\n========== SAVE BOWLING PERFORMANCE ==========")

    if not get_yes_no(
        "Save this match to the bowling career database? (yes/no): "
    ):

        print("\nPerformance was not saved.")
        return

    save_bowling_performance(
        player_name=name,
        team=team,
        opponent=opponent,
        format_name=format_name,
        match_date=match_date,
        completed_overs=overs,
        additional_balls=additional_balls,
        runs_conceded=runs,
        wickets=wickets,
        maidens=maidens,
        dot_balls=dots,
        fours_conceded=fours,
        sixes_conceded=sixes,
        innings_records=innings_performance["records"]
    )

    print("\nBowling performance saved successfully!")


# ============================================================
# MAIN BOWLING ANALYSIS
# ============================================================

def run_bowling():

    print("\n======================================")
    print("          BOWLING ANALYSIS 2.4")
    print("======================================")

    name = get_text("Bowler name: ")

    team = get_text("Team: ")

    format_name = get_format()

    print("\n========== MATCH INFORMATION ==========")

    opponent = get_optional_text(
        "Opponent name (optional): "
    )

    match_date = get_optional_text(
        "Match date (YYYY-MM-DD, optional): "
    )

    if not validate_date(match_date):

        print("Invalid date. Use a real date in YYYY-MM-DD format.")
        return

    if format_name == "TEST":

        innings = get_int(
            "Bowling innings in this match (1-2): ",
            1,
            2
        )

    else:

        innings = 1

        print("Bowling innings in this match: 1 (automatic)")

    print("\n========== BOWLING FIGURES ==========")

    overs = get_int("Completed overs: ")

    additional_balls = get_int(
        "Additional legal balls (0-5): ",
        0,
        5
    )

    total_balls = overs * 6 + additional_balls

    runs = get_int("Runs conceded: ")

    wickets = get_int("Bowler-credited wickets: ")

    if wickets > 10:

        print("A bowler cannot take more than 10 wickets in an innings.")
        return

    if total_balls == 0 and (runs > 0 or wickets > 0):

        print("Invalid figures: runs or wickets recorded without balls.")
        return

    maidens = get_int(
        "Maiden overs: ",
        0,
        overs
    )

    if maidens > total_balls // 6:

        print("Maiden overs cannot exceed completed overs.")
        return

    print("\n========== BALL ANALYSIS ==========")

    dots = get_int(
        "Dot balls: ",
        0,
        total_balls
    )

    fours = get_int("Fours conceded: ")

    sixes = get_int("Sixes conceded: ")

    if dots + fours + sixes > total_balls:

        print("Dots, fours and sixes cannot exceed legal balls.")
        return

    boundary_runs = fours * 4 + sixes * 6

    if boundary_runs > runs:

        print("Boundary runs cannot exceed total runs conceded.")
        return

    economy = (
        runs / total_balls * 6 if total_balls else 0
    )

    average = (
        runs / wickets if wickets else 0
    )

    strike_rate = (
        total_balls / wickets if wickets else 0
    )

    dot_percentage = (
        dots / total_balls * 100 if total_balls else 0
    )

    boundary_percentage = (
        boundary_runs / runs * 100 if runs else 0
    )

    # ========================================================
    # INNINGS-WISE PERFORMANCE
    # ========================================================

    innings_performance = get_innings_performance(
        innings,
        runs,
        wickets,
        format_name
    )

    if innings_performance is None:

        print("\nPlease run the analysis again with correct innings figures.")
        return

    best_wickets = innings_performance["best_wickets"]

    best_runs = innings_performance["best_runs"]

    four_wicket_hauls = innings_performance["four_wicket_hauls"]

    five_wicket_hauls = innings_performance["five_wicket_hauls"]

    # ========================================================
    # WICKET BREAKDOWN
    # ========================================================

    wicket_breakdown = get_wicket_analysis(wickets)

    if wicket_breakdown is None:

        print("Please run the analysis again with a correct breakdown.")
        return

    # ========================================================
    # PHASE STATISTICS
    # ========================================================

    phases = get_phase_statistics(format_name)

    if phases is None:

        print("Invalid phase statistics. Please run again.")
        return

    if phases:

        phase_balls = sum(
            item["balls"] for item in phases.values()
        )

        phase_runs = sum(
            item["runs"] for item in phases.values()
        )

        phase_wickets = sum(
            item["wickets"] for item in phases.values()
        )

        if (
            phase_balls != total_balls
            or phase_runs != runs
            or phase_wickets != wickets
        ):

            print("\nWARNING: Phase totals do not match overall figures.")

            print("Phase balls:", phase_balls)
            print("Overall balls:", total_balls)

            print("Phase runs:", phase_runs)
            print("Overall runs:", runs)

            print("Phase wickets:", phase_wickets)
            print("Overall wickets:", wickets)

    # ========================================================
    # RATING
    # ========================================================

    rating = calculate_rating(
        economy,
        average,
        strike_rate,
        dot_percentage,
        wickets,
        format_name
    )

    # ========================================================
    # FINAL REPORT
    # ========================================================

    print("\n\n======================================")
    print("          BOWLING PERFORMANCE REPORT")
    print("======================================")

    print("\nPLAYER INFORMATION")

    print("Player:", name)
    print("Team:", team)
    print("Opponent:", opponent if opponent else "Not entered")
    print("Match date:", match_date if match_date else "Not entered")
    print("Format:", format_name)
    print("Bowling innings in this match:", innings)

    print("\nBOWLING STATISTICS")

    print_line()

    print("Overs:", str(overs) + "." + str(additional_balls))
    print("Runs conceded:", runs)
    print("Wickets:", wickets)
    print("Maiden overs:", maidens)
    print("Economy:", round(economy, 2))

    print(
        "Bowling average:",
        round(average, 2) if wickets else "N/A"
    )

    print(
        "Bowling strike rate:",
        round(strike_rate, 2) if wickets else "N/A"
    )

    print("\nBALL ANALYSIS")

    print("Dot balls:", dots)
    print("Dot-ball percentage:", round(dot_percentage, 2))
    print("Fours conceded:", fours)
    print("Sixes conceded:", sixes)
    print("Boundary runs conceded:", boundary_runs)
    print("Boundary-run percentage:", round(boundary_percentage, 2))

    print("\nWICKET BREAKDOWN")

    for dismissal, count in wicket_breakdown["types"].items():

        print(dismissal + ":", count)

    print("Run outs:", wicket_breakdown["run_outs"])

    print(
        "Other non-bowler dismissals:",
        wicket_breakdown["other_non_bowler"]
    )

    print("\nAUTOMATIC INNINGS PERFORMANCE")

    for item in innings_performance["records"]:

        print(
            "Innings",
            item["innings"],
            ":",
            str(item["wickets"]) + "/" + str(item["runs"])
        )

    print("\nBEST BOWLING FIGURES")

    print(f"{best_wickets}/{best_runs}")

    print("Four-wicket hauls:", four_wicket_hauls)

    print("Five-wicket hauls:", five_wicket_hauls)

    print("\nOVERALL PERFORMANCE RATING")

    print(f"{rating}/100")

    print("(Preliminary internal rating, not an industry-standard metric.)")

    if rating >= 85:
        print("Assessment: Outstanding")

    elif rating >= 70:
        print("Assessment: Very Good")

    elif rating >= 55:
        print("Assessment: Good")

    elif rating >= 40:
        print("Assessment: Average")

    else:
        print("Assessment: Needs Improvement")

    display_phase_report(phases)

    generate_scouting_report(
        economy,
        average,
        strike_rate,
        dot_percentage,
        boundary_runs,
        runs,
        wickets,
        format_name
    )

    # ========================================================
    # SAVE TO CAREER DATABASE
    # ========================================================

    save_to_career_database(
        name,
        team,
        format_name,
        opponent,
        match_date,
        overs,
        additional_balls,
        runs,
        wickets,
        maidens,
        dots,
        fours,
        sixes,
        innings_performance
    )

    print("\n======================================")
    print("       END OF BOWLING REPORT")
    print("======================================")


# ============================================================
# DIRECT EXECUTION
# ============================================================

if __name__ == "__main__":

    run_bowling()
