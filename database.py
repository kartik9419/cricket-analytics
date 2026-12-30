
import sqlite3
from pathlib import Path

DATABASE_NAME = Path(__file__).resolve().with_name("cricket.db")


# ==========================================================
# DATABASE CONNECTION
# ==========================================================

def get_connection():

    conn = sqlite3.connect(DATABASE_NAME)
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# ==========================================================
# CREATE PLAYER DATABASE TABLE
# ==========================================================

def create_database():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            team TEXT,
            format TEXT,
            role TEXT,
            matches INTEGER,
            runs INTEGER,
            balls_faced INTEGER,
            wickets INTEGER
        )
    """)

    conn.commit()
    conn.close()


# ==========================================================
# CREATE TEAM MATCH TABLES
# ==========================================================

def create_team_matches_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS team_matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            team TEXT,
            opponent TEXT,
            format TEXT,
            innings INTEGER,
            total_runs INTEGER,
            wickets INTEGER,
            balls INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS team_batting_scorecard (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            match_id INTEGER,
            innings INTEGER,
            batsman_name TEXT,
            batting_position INTEGER,
            runs INTEGER,
            balls_faced INTEGER,
            fours INTEGER,
            sixes INTEGER,
            not_out TEXT,
            dismissal TEXT,
            FOREIGN KEY (match_id) REFERENCES team_matches(id)
        )
    """)

    conn.commit()
    conn.close()


# ==========================================================
# BALL-BY-BALL MATCH RECORDING DATABASE
# ==========================================================

def create_ball_by_ball_tables():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scoring_matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            team1 TEXT NOT NULL,
            team2 TEXT NOT NULL,
            format TEXT NOT NULL,
            venue TEXT,
            match_date TEXT,
            status TEXT DEFAULT 'NOT STARTED',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scoring_innings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            match_id INTEGER NOT NULL,
            innings_number INTEGER NOT NULL,
            batting_team TEXT NOT NULL,
            bowling_team TEXT NOT NULL,
            total_runs INTEGER DEFAULT 0,
            wickets INTEGER DEFAULT 0,
            legal_balls INTEGER DEFAULT 0,
            extras INTEGER DEFAULT 0,
            status TEXT DEFAULT 'NOT STARTED',
            FOREIGN KEY (match_id)
                REFERENCES scoring_matches(id),
            UNIQUE(match_id, innings_number)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scoring_deliveries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            innings_id INTEGER NOT NULL,
            over_number INTEGER NOT NULL,
            delivery_number INTEGER NOT NULL,
            striker TEXT NOT NULL,
            non_striker TEXT NOT NULL,
            bowler TEXT NOT NULL,
            batter_runs INTEGER DEFAULT 0,
            extras_type TEXT DEFAULT 'none',
            extras_runs INTEGER DEFAULT 0,
            total_runs INTEGER DEFAULT 0,
            is_legal INTEGER DEFAULT 1,
            is_wicket INTEGER DEFAULT 0,
            wicket_type TEXT,
            dismissed_batter TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (innings_id)
                REFERENCES scoring_innings(id),
            UNIQUE(innings_id, over_number, delivery_number)
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_scoring_innings_match
        ON scoring_innings(match_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_scoring_deliveries_innings
        ON scoring_deliveries(innings_id)
    """)

    conn.commit()
    conn.close()

    print("\nBall-by-ball database tables created successfully!")


# ==========================================================
# BOWLING CAREER DATABASE 2.2
# ==========================================================

def create_bowling_tables():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bowling_matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT NOT NULL,
            team TEXT,
            opponent TEXT,
            format TEXT NOT NULL,
            match_date TEXT,
            completed_overs INTEGER DEFAULT 0,
            additional_balls INTEGER DEFAULT 0,
            runs_conceded INTEGER DEFAULT 0,
            wickets INTEGER DEFAULT 0,
            maidens INTEGER DEFAULT 0,
            dot_balls INTEGER DEFAULT 0,
            fours_conceded INTEGER DEFAULT 0,
            sixes_conceded INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bowling_innings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bowling_match_id INTEGER NOT NULL,
            innings_number INTEGER NOT NULL,
            runs_conceded INTEGER DEFAULT 0,
            wickets INTEGER DEFAULT 0,
            FOREIGN KEY (bowling_match_id)
                REFERENCES bowling_matches(id)
                ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_bowling_player
        ON bowling_matches(player_name)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_bowling_format
        ON bowling_matches(format)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_bowling_innings_match
        ON bowling_innings(bowling_match_id)
    """)

    conn.commit()
    conn.close()

    print("\nBowling career database created successfully!")


# ==========================================================
# PLAYER DATABASE FUNCTIONS
# ==========================================================

def save_player():

    conn = get_connection()
    cursor = conn.cursor()

    print("\n===== SAVE PLAYER =====")

    try:

        name = input("Player name: ").strip()
        team = input("Team: ").strip()
        format_name = input("Format: ").strip()
        role = input("Role: ").strip()

        matches = int(input("Matches: "))
        runs = int(input("Runs: "))
        balls = int(input("Balls faced: "))
        wickets = int(input("Wickets: "))

        cursor.execute("""
            INSERT INTO players
            (name, team, format, role, matches, runs, balls_faced, wickets)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            name, team, format_name, role,
            matches, runs, balls, wickets
        ))

        conn.commit()

        print("\nPlayer saved successfully!")

    except ValueError:

        print("\nPlease enter valid numbers.")

    finally:

        conn.close()


def view_players():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM players ORDER BY id")

    players = cursor.fetchall()

    print("\n===== PLAYER DATABASE =====")

    if not players:

        print("No players found.")

    else:

        for p in players:

            print(f"\nPlayer ID: {p[0]}")
            print(f"Name: {p[1]}")
            print(f"Team: {p[2]}")
            print(f"Format: {p[3]}")
            print(f"Role: {p[4]}")
            print(f"Matches: {p[5]}")
            print(f"Runs: {p[6]}")
            print(f"Balls Faced: {p[7]}")
            print(f"Wickets: {p[8]}")

    conn.close()


def search_player():

    conn = get_connection()
    cursor = conn.cursor()

    name = input("\nEnter player name to search: ").strip()

    cursor.execute("""
        SELECT * FROM players
        WHERE name LIKE ?
    """, ('%' + name + '%',))

    players = cursor.fetchall()

    print("\n===== SEARCH RESULTS =====")

    if not players:

        print("No player found.")

    else:

        for p in players:

            print(f"\nPlayer ID: {p[0]}")
            print(f"Name: {p[1]}")
            print(f"Team: {p[2]}")
            print(f"Format: {p[3]}")
            print(f"Role: {p[4]}")
            print(f"Matches: {p[5]}")
            print(f"Runs: {p[6]}")
            print(f"Balls Faced: {p[7]}")
            print(f"Wickets: {p[8]}")

    conn.close()


# ==========================================================
# SAVE TEAM MATCH
# ==========================================================

def save_team_match(team, opponent, format_name,
                    innings, total_runs, wickets, balls):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO team_matches
        (team, opponent, format, innings, total_runs, wickets, balls)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        team, opponent, format_name,
        innings, total_runs, wickets, balls
    ))

    match_id = cursor.lastrowid

    conn.commit()
    conn.close()

    print("\nMatch analysis saved successfully!")
    print("Match ID:", match_id)

    return match_id


# ==========================================================
# SAVE TEAM BATTING SCORECARD
# ==========================================================

def save_team_batting_scorecard(match_id, innings, batsmen):

    conn = get_connection()
    cursor = conn.cursor()

    for item in batsmen:

        cursor.execute("""
            INSERT INTO team_batting_scorecard (
                match_id, innings, batsman_name, batting_position,
                runs, balls_faced, fours, sixes, not_out, dismissal
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            match_id,
            innings,
            item["name"],
            item["position"],
            item["runs"],
            item["balls"],
            item["fours"],
            item["sixes"],
            item["not_out"],
            item["dismissal"]
        ))

    conn.commit()
    conn.close()

    print("\nBatting scorecard saved successfully!")


# ==========================================================
# SAVE BOWLING PERFORMANCE
# ==========================================================

def save_bowling_performance(
    player_name,
    team,
    opponent,
    format_name,
    match_date,
    completed_overs,
    additional_balls,
    runs_conceded,
    wickets,
    maidens,
    dot_balls,
    fours_conceded,
    sixes_conceded,
    innings_records
):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute("""
            INSERT INTO bowling_matches (
                player_name,
                team,
                opponent,
                format,
                match_date,
                completed_overs,
                additional_balls,
                runs_conceded,
                wickets,
                maidens,
                dot_balls,
                fours_conceded,
                sixes_conceded
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            player_name,
            team,
            opponent,
            format_name.upper(),
            match_date,
            completed_overs,
            additional_balls,
            runs_conceded,
            wickets,
            maidens,
            dot_balls,
            fours_conceded,
            sixes_conceded
        ))

        match_id = cursor.lastrowid

        for item in innings_records:

            cursor.execute("""
                INSERT INTO bowling_innings (
                    bowling_match_id,
                    innings_number,
                    runs_conceded,
                    wickets
                )
                VALUES (?, ?, ?, ?)
            """, (
                match_id,
                item["innings"],
                item["runs"],
                item["wickets"]
            ))

        conn.commit()

        print("\nBowling performance saved successfully!")
        print("Bowling Match ID:", match_id)

        return match_id

    except Exception as error:

        conn.rollback()
        print("\nUnable to save bowling performance:", error)
        return None

    finally:

        conn.close()


# ==========================================================
# BOWLING CAREER STATISTICS
# ==========================================================

def view_bowling_career():

    print("\n======================================")
    print("       BOWLING CAREER STATISTICS")
    print("======================================")

    player_name = input("\nEnter bowler name: ").strip()

    if not player_name:
        print("\nPlayer name cannot be empty.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM bowling_matches
        WHERE LOWER(player_name) = LOWER(?)
        ORDER BY match_date, id
    """, (player_name,))

    matches = cursor.fetchall()

    if not matches:

        print("\nNo saved bowling performances found.")
        conn.close()
        return

    def calculate(records):

        match_ids = [r[0] for r in records]

        total_matches = len(records)

        total_overs = sum(r[6] or 0 for r in records)
        total_extra_balls = sum(r[7] or 0 for r in records)

        total_balls = total_overs * 6 + total_extra_balls

        total_runs = sum(r[8] or 0 for r in records)
        total_wickets = sum(r[9] or 0 for r in records)

        total_maidens = sum(r[10] or 0 for r in records)
        total_dots = sum(r[11] or 0 for r in records)

        total_fours = sum(r[12] or 0 for r in records)
        total_sixes = sum(r[13] or 0 for r in records)

        economy = (
            total_runs / total_balls * 6
            if total_balls else 0
        )

        average = (
            total_runs / total_wickets
            if total_wickets else None
        )

        strike_rate = (
            total_balls / total_wickets
            if total_wickets else None
        )

        dot_percentage = (
            total_dots / total_balls * 100
            if total_balls else 0
        )

        boundary_runs = total_fours * 4 + total_sixes * 6

        boundary_percentage = (
            boundary_runs / total_runs * 100
            if total_runs else 0
        )

        innings_records = []

        for match_id in match_ids:

            cursor.execute("""
                SELECT runs_conceded, wickets
                FROM bowling_innings
                WHERE bowling_match_id = ?
                ORDER BY innings_number
            """, (match_id,))

            innings_records.extend(cursor.fetchall())

        best = None

        if innings_records:

            best = max(
                innings_records,
                key=lambda item: (item[1], -item[0])
            )

        four_wicket_hauls = sum(
            1 for item in innings_records
            if item[1] == 4
        )

        five_wicket_hauls = sum(
            1 for item in innings_records
            if item[1] >= 5
        )

        return {
            "matches": total_matches,
            "innings": len(innings_records),
            "overs": total_balls // 6,
            "balls": total_balls % 6,
            "total_balls": total_balls,
            "runs": total_runs,
            "wickets": total_wickets,
            "maidens": total_maidens,
            "dots": total_dots,
            "fours": total_fours,
            "sixes": total_sixes,
            "economy": economy,
            "average": average,
            "strike_rate": strike_rate,
            "dot_percentage": dot_percentage,
            "boundary_percentage": boundary_percentage,
            "best": best,
            "four_wicket_hauls": four_wicket_hauls,
            "five_wicket_hauls": five_wicket_hauls
        }

    # OVERALL CAREER

    stats = calculate(matches)

    print("\n======================================")
    print("PLAYER:", matches[0][1])
    print("TEAM:", matches[-1][2])
    print("======================================")

    print("\n========== CAREER STATISTICS ==========")

    print("Matches:", stats["matches"])
    print("Bowling innings:", stats["innings"])
    print("Total overs:", str(stats["overs"]) + "." + str(stats["balls"]))
    print("Runs conceded:", stats["runs"])
    print("Total wickets:", stats["wickets"])
    print("Maiden overs:", stats["maidens"])

    print(
        "Bowling average:",
        round(stats["average"], 2)
        if stats["average"] is not None else "N/A"
    )

    print("Economy:", round(stats["economy"], 2))

    print(
        "Bowling strike rate:",
        round(stats["strike_rate"], 2)
        if stats["strike_rate"] is not None else "N/A"
    )

    print("Dot balls:", stats["dots"])
    print("Dot-ball percentage:", round(stats["dot_percentage"], 2))
    print("Fours conceded:", stats["fours"])
    print("Sixes conceded:", stats["sixes"])

    print(
        "Boundary-run percentage:",
        round(stats["boundary_percentage"], 2)
    )

    print("\n========== AUTOMATIC CAREER RECORDS ==========")

    if stats["best"]:

        print(
            "Best bowling figures:",
            str(stats["best"][1]) + "/" + str(stats["best"][0])
        )

    else:

        print("Best bowling figures: N/A")

    print("Four-wicket hauls:", stats["four_wicket_hauls"])
    print("Five-wicket hauls:", stats["five_wicket_hauls"])

    # FORMAT-WISE CAREER STATISTICS

    print("\n========== FORMAT-WISE CAREER ==========")

    for fmt in ["TEST", "ODI", "T20", "T10"]:

        selected = [
            match for match in matches
            if str(match[4]).upper() == fmt
        ]

        if not selected:
            continue

        s = calculate(selected)

        print("\n----------", fmt, "----------")

        print("Matches:", s["matches"])
        print("Innings:", s["innings"])
        print("Runs:", s["runs"])
        print("Wickets:", s["wickets"])

        print(
            "Average:",
            round(s["average"], 2)
            if s["average"] is not None else "N/A"
        )

        print("Economy:", round(s["economy"], 2))

        print(
            "Strike rate:",
            round(s["strike_rate"], 2)
            if s["strike_rate"] is not None else "N/A"
        )

        if s["best"]:

            print(
                "Best figures:",
                str(s["best"][1]) + "/" + str(s["best"][0])
            )

        print("4-wicket hauls:", s["four_wicket_hauls"])
        print("5-wicket hauls:", s["five_wicket_hauls"])

    # MATCH HISTORY

    print("\n========== MATCH HISTORY ==========")

    for match in matches:

        print("\nMatch ID:", match[0])
        print("Player:", match[1])
        print("Team:", match[2])
        print("Opponent:", match[3])
        print("Format:", match[4])
        print("Date:", match[5])
        print("Overs:", str(match[6]) + "." + str(match[7]))
        print("Runs:", match[8])
        print("Wickets:", match[9])

    conn.close()

    print("\n======================================")
    print("     CAREER ANALYSIS COMPLETED")
    print("======================================")


# ==========================================================
# TEAM MATCH HISTORY
# ==========================================================

def print_match(match):

    print(f"\nMatch ID: {match[0]}")
    print(f"Team: {match[1]}")
    print(f"Opponent: {match[2]}")
    print(f"Format: {match[3]}")
    print(f"Innings: {match[4]}")
    print(f"Total Runs: {match[5]}")
    print(f"Wickets: {match[6]}")
    print(f"Balls: {match[7]}")
    print(f"Saved Date: {match[8]}")


def view_team_matches():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM team_matches
        ORDER BY id DESC
    """)

    matches = cursor.fetchall()

    print("\n===== SAVED TEAM MATCHES =====")

    if not matches:

        print("No saved matches found.")

    else:

        for match in matches:
            print_match(match)

    conn.close()


def search_team_matches():

    search_name = input("\nEnter team name to search: ").strip()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM team_matches
        WHERE team LIKE ? OR opponent LIKE ?
        ORDER BY id DESC
    """, (
        '%' + search_name + '%',
        '%' + search_name + '%'
    ))

    matches = cursor.fetchall()

    print("\n===== MATCH SEARCH RESULTS =====")

    if not matches:

        print("No matches found.")

    else:

        for match in matches:
            print_match(match)

    conn.close()


def view_match_details():

    print("\n===== VIEW MATCH DETAILS =====")

    try:

        match_id = int(input("Enter Match ID: "))

    except ValueError:

        print("\nPlease enter a valid numeric Match ID.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM team_matches
        WHERE id = ?
    """, (match_id,))

    match = cursor.fetchone()

    if match is None:

        print("\nNo match found with this ID.")

    else:

        print("\n================================")
        print("          MATCH DETAILS")
        print("================================")

        print_match(match)

    conn.close()


def view_batting_scorecard():

    print("\n===== VIEW BATTING SCORECARD =====")

    try:

        match_id = int(input("Enter Match ID: "))

    except ValueError:

        print("\nPlease enter a valid numeric Match ID.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT team, opponent, format
        FROM team_matches
        WHERE id = ?
    """, (match_id,))

    match = cursor.fetchone()

    if match is None:

        print("\nNo match found with this ID.")
        conn.close()
        return

    print("\nMatch:", match[0], "vs", match[1])
    print("Format:", match[2])

    cursor.execute("""
        SELECT innings, batsman_name, batting_position,
               runs, balls_faced, fours, sixes, not_out, dismissal
        FROM team_batting_scorecard
        WHERE match_id = ?
        ORDER BY innings, batting_position
    """, (match_id,))

    scorecard = cursor.fetchall()

    if not scorecard:

        print("\nNo batting scorecard saved for this match.")

    else:

        current_innings = None

        for p in scorecard:

            if p[0] != current_innings:

                current_innings = p[0]
                print("\n===== INNINGS", current_innings, "=====")

            print("\nPosition:", p[2])
            print("Batsman:", p[1])
            print("Runs:", p[3])
            print("Balls:", p[4])
            print("Fours:", p[5])
            print("Sixes:", p[6])
            print("Not Out:", p[7])
            print("Dismissal:", p[8])

    conn.close()


# ==========================================================
# TEAM STATISTICS
# ==========================================================

def calculate_team_statistics():

    print("\n====================================")
    print("         TEAM STATISTICS")
    print("====================================")

    team_name = input(
        "Enter team name (or press Enter for all teams): "
    ).strip()

    conn = get_connection()
    cursor = conn.cursor()

    if team_name:

        cursor.execute("""
            SELECT team, format, total_runs, wickets, balls
            FROM team_matches
            WHERE LOWER(team) = LOWER(?)
            ORDER BY format
        """, (team_name,))

    else:

        cursor.execute("""
            SELECT team, format, total_runs, wickets, balls
            FROM team_matches
            ORDER BY team, format
        """)

    records = cursor.fetchall()
    conn.close()

    if not records:

        print("\nNo saved batting records found.")
        return

    def show_stats(title, data):

        count = len(data)

        runs = sum(r[2] or 0 for r in data)
        wickets = sum(r[3] or 0 for r in data)
        balls = sum(r[4] or 0 for r in data)

        scores = [r[2] or 0 for r in data]

        run_rate = runs / (balls / 6) if balls else 0

        print("\n==========", title, "==========")
        print("Innings records:", count)
        print("Total runs:", runs)
        print("Total wickets lost:", wickets)
        print("Average team score:", round(runs / count, 2))
        print("Highest team score:", max(scores))
        print("Lowest team score:", min(scores))
        print("Average wickets lost:", round(wickets / count, 2))
        print("Combined run rate:", round(run_rate, 2))

    show_stats("OVERALL STATISTICS", records)

    print("\n========== FORMAT-WISE STATISTICS ==========")

    for fmt in ["TEST", "ODI", "T20", "T10"]:

        selected = [
            r for r in records
            if str(r[1]).strip().upper() == fmt
        ]

        if selected:
            show_stats(fmt + " STATISTICS", selected)

    print("\n====================================")
    print("       STATISTICS COMPLETED")
    print("====================================")


# ==========================================================
# TEAM PERFORMANCE COMPARISON
# ==========================================================

def compare_teams():

    print("\n====================================")
    print("       TEAM PERFORMANCE COMPARISON")
    print("====================================")

    team1 = input("Enter first team name: ").strip()
    team2 = input("Enter second team name: ").strip()

    if not team1 or not team2:

        print("\nTeam names cannot be empty.")
        return

    if team1.lower() == team2.lower():

        print("\nPlease enter two different teams.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    def get_records(team):

        cursor.execute("""
            SELECT format, total_runs, wickets, balls
            FROM team_matches
            WHERE LOWER(team) = LOWER(?)
        """, (team,))

        return cursor.fetchall()

    records1 = get_records(team1)
    records2 = get_records(team2)

    conn.close()

    if not records1:
        print("\nNo saved batting records found for", team1)

    if not records2:
        print("\nNo saved batting records found for", team2)

    if not records1 or not records2:
        return

    def stats(data):

        count = len(data)

        runs = sum(r[1] or 0 for r in data)
        wickets = sum(r[2] or 0 for r in data)
        balls = sum(r[3] or 0 for r in data)

        scores = [r[1] or 0 for r in data]

        return {
            "innings": count,
            "runs": runs,
            "average": runs / count,
            "highest": max(scores),
            "lowest": min(scores),
            "wickets": wickets,
            "average_wickets": wickets / count,
            "run_rate": runs / (balls / 6) if balls else 0
        }

    def display(title, data1, data2):

        s1 = stats(data1) if data1 else None
        s2 = stats(data2) if data2 else None

        print("\n==========", title, "==========")
        print("\nStatistic".ljust(25), team1.ljust(18), team2)
        print("-" * 65)

        metrics = [
            ("Innings recorded", "innings"),
            ("Total runs", "runs"),
            ("Average score", "average"),
            ("Highest score", "highest"),
            ("Lowest score", "lowest"),
            ("Total wickets", "wickets"),
            ("Average wickets", "average_wickets"),
            ("Run rate", "run_rate")
        ]

        for label, key in metrics:

            v1 = round(s1[key], 2) if s1 else "No data"
            v2 = round(s2[key], 2) if s2 else "No data"

            print(label.ljust(25), str(v1).ljust(18), v2)

    display("OVERALL COMPARISON", records1, records2)

    for fmt in ["TEST", "ODI", "T20", "T10"]:

        data1 = [
            r for r in records1
            if str(r[0]).upper() == fmt
        ]

        data2 = [
            r for r in records2
            if str(r[0]).upper() == fmt
        ]

        if data1 or data2:
            display(fmt + " COMPARISON", data1, data2)

    print("\n====================================")
    print("       COMPARISON COMPLETED")
    print("====================================")


# ==========================================================
# PLAYER PERFORMANCE STATISTICS
# ==========================================================

def player_performance_statistics():

    print("\n====================================")
    print("     PLAYER PERFORMANCE STATISTICS")
    print("====================================")

    player_name = input("\nEnter player name: ").strip()

    if not player_name:
        print("\nPlayer name cannot be empty.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT s.batsman_name, tm.format, s.runs, s.balls_faced,
               s.fours, s.sixes, s.not_out, s.match_id
        FROM team_batting_scorecard s
        JOIN team_matches tm ON s.match_id = tm.id
        WHERE LOWER(s.batsman_name) LIKE LOWER(?)
        ORDER BY tm.format
    """, ('%' + player_name + '%',))

    records = cursor.fetchall()
    conn.close()

    if not records:
        print("\nNo saved batting records found for this player.")
        return

    def calculate(data):

        innings = len(data)

        runs = sum(r[2] or 0 for r in data)
        balls = sum(r[3] or 0 for r in data)
        fours = sum(r[4] or 0 for r in data)
        sixes = sum(r[5] or 0 for r in data)

        not_outs = sum(
            1 for r in data
            if str(r[6]).strip().lower()
            in ["yes", "y", "true", "1"]
        )

        dismissals = innings - not_outs

        average = runs / dismissals if dismissals else None
        strike_rate = runs / balls * 100 if balls else 0

        scores = [r[2] or 0 for r in data]

        return {
            "matches": len(set(r[7] for r in data)),
            "innings": innings,
            "runs": runs,
            "balls": balls,
            "fours": fours,
            "sixes": sixes,
            "not_outs": not_outs,
            "average": average,
            "strike_rate": strike_rate,
            "highest": max(scores),
            "thirties": sum(1 for x in scores if 30 <= x < 50),
            "fifties": sum(1 for x in scores if 50 <= x < 100),
            "hundreds": sum(1 for x in scores if x >= 100)
        }

    def display(title, data):

        s = calculate(data)

        boundary_runs = s["fours"] * 4 + s["sixes"] * 6

        boundary_pct = (
            boundary_runs / s["runs"] * 100
            if s["runs"] else 0
        )

        print("\n==========", title, "==========")
        print("Matches recorded:", s["matches"])
        print("Innings:", s["innings"])
        print("Not outs:", s["not_outs"])
        print("Total runs:", s["runs"])
        print("Total balls faced:", s["balls"])
        print("Highest score:", s["highest"])

        print(
            "Batting average:",
            round(s["average"], 2)
            if s["average"] is not None else "Not available"
        )

        print("Strike rate:", round(s["strike_rate"], 2))
        print("Total fours:", s["fours"])
        print("Total sixes:", s["sixes"])
        print("Boundary runs:", boundary_runs)
        print("Boundary percentage:", round(boundary_pct, 2), "%")
        print("30s:", s["thirties"])
        print("50s:", s["fifties"])
        print("100s:", s["hundreds"])

    full_name = records[0][0]

    print("\n====================================")
    print("PLAYER:", full_name)
    print("====================================")

    display("OVERALL CAREER STATISTICS", records)

    print("\n========== FORMAT-WISE STATISTICS ==========")

    for fmt in ["TEST", "ODI", "T20", "T10"]:

        selected = [
            r for r in records
            if str(r[1]).strip().upper() == fmt
        ]

        if selected:
            display(fmt + " STATISTICS", selected)

    print("\n====================================")
    print("    PLAYER STATISTICS COMPLETED")
    print("====================================")


# ==========================================================
# ADVANCED PLAYER COMPARISON
# ==========================================================

def compare_players():

    print("\n====================================")
    print("      ADVANCED PLAYER COMPARISON")
    print("====================================")

    player1 = input("\nEnter first player name: ").strip()
    player2 = input("Enter second player name: ").strip()

    if not player1 or not player2:
        print("\nPlayer names cannot be empty.")
        return

    if player1.lower() == player2.lower():
        print("\nPlease enter two different players.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    def get_player_records(name):

        cursor.execute("""
            SELECT s.batsman_name, tm.format, s.runs, s.balls_faced,
                   s.fours, s.sixes, s.not_out, s.match_id
            FROM team_batting_scorecard s
            JOIN team_matches tm ON s.match_id = tm.id
            WHERE LOWER(s.batsman_name) = LOWER(?)
            ORDER BY tm.format, s.match_id
        """, (name,))

        return cursor.fetchall()

    records1 = get_player_records(player1)
    records2 = get_player_records(player2)

    conn.close()

    if not records1:
        print("\nNo saved batting records found for", player1)

    if not records2:
        print("\nNo saved batting records found for", player2)

    if not records1 or not records2:
        return

    name1 = records1[0][0]
    name2 = records2[0][0]

    def calculate_stats(data):

        innings = len(data)

        runs = sum(r[2] or 0 for r in data)
        balls = sum(r[3] or 0 for r in data)
        fours = sum(r[4] or 0 for r in data)
        sixes = sum(r[5] or 0 for r in data)

        not_outs = sum(
            1 for r in data
            if str(r[6]).strip().lower()
            in ["yes", "y", "true", "1"]
        )

        dismissals = innings - not_outs

        average = runs / dismissals if dismissals else None
        strike_rate = runs / balls * 100 if balls else 0

        scores = [r[2] or 0 for r in data]

        boundary_runs = fours * 4 + sixes * 6

        boundary_pct = (
            boundary_runs / runs * 100
            if runs else 0
        )

        return {
            "matches": len(set(r[7] for r in data)),
            "innings": innings,
            "runs": runs,
            "balls": balls,
            "highest": max(scores),
            "not_outs": not_outs,
            "average": average,
            "strike_rate": strike_rate,
            "fours": fours,
            "sixes": sixes,
            "boundary_percentage": boundary_pct,
            "thirties": sum(1 for x in scores if 30 <= x < 50),
            "fifties": sum(1 for x in scores if 50 <= x < 100),
            "hundreds": sum(1 for x in scores if x >= 100),
            "consistency": (
                sum(1 for x in scores if x >= 30) / innings * 100
                if innings else 0
            )
        }

    def display_comparison(title, data1, data2):

        stats1 = calculate_stats(data1) if data1 else None
        stats2 = calculate_stats(data2) if data2 else None

        print("\n====================================")
        print("       ", title)
        print("====================================")

        print("\nStatistic".ljust(25), name1.ljust(18), name2)
        print("-" * 65)

        metrics = [
            ("Innings", "innings"),
            ("Matches recorded", "matches"),
            ("Total runs", "runs"),
            ("Total balls", "balls"),
            ("Highest score", "highest"),
            ("Not outs", "not_outs"),
            ("Batting average", "average"),
            ("Strike rate", "strike_rate"),
            ("Total fours", "fours"),
            ("Total sixes", "sixes"),
            ("Boundary percentage", "boundary_percentage"),
            ("30s", "thirties"),
            ("50s", "fifties"),
            ("100s", "hundreds"),
            ("Consistency (30+)", "consistency")
        ]

        leads1 = 0
        leads2 = 0

        for label, key in metrics:

            value1 = stats1[key] if stats1 else None
            value2 = stats2[key] if stats2 else None

            display1 = (
                round(value1, 2)
                if value1 is not None else "No data"
            )

            display2 = (
                round(value2, 2)
                if value2 is not None else "No data"
            )

            print(
                label.ljust(25),
                str(display1).ljust(18),
                display2
            )

            if value1 is not None and value2 is not None:

                if value1 > value2:
                    leads1 += 1

                elif value2 > value1:
                    leads2 += 1

        print("\n---------- CATEGORY LEADERS ----------")

        if leads1 > leads2:
            print(name1, "leads in more statistical categories.")

        elif leads2 > leads1:
            print(name2, "leads in more statistical categories.")

        else:
            print("Both players lead in an equal number of categories.")

        print("\nCategory leads:")
        print(name1 + ":", leads1)
        print(name2 + ":", leads2)

    display_comparison(
        "OVERALL CAREER COMPARISON",
        records1,
        records2
    )

    for fmt in ["TEST", "ODI", "T20", "T10"]:

        data1 = [
            r for r in records1
            if str(r[1]).strip().upper() == fmt
        ]

        data2 = [
            r for r in records2
            if str(r[1]).strip().upper() == fmt
        ]

        if data1 or data2:

            display_comparison(
                fmt + " COMPARISON",
                data1,
                data2
            )

    print("\n====================================")
    print("   ADVANCED PLAYER COMPARISON DONE")
    print("====================================")


# ==========================================================
# ADVANCED PLAYER SCOUTING REPORT
# ==========================================================

def player_scouting_report():

    print("\n====================================")
    print("       PLAYER SCOUTING REPORT")
    print("====================================")

    player_name = input("\nEnter batsman name: ").strip()

    if not player_name:
        print("\nPlayer name cannot be empty.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            s.batsman_name,
            tm.format,
            s.runs,
            s.balls_faced,
            s.fours,
            s.sixes,
            s.not_out
        FROM team_batting_scorecard s
        JOIN team_matches tm
            ON s.match_id = tm.id
        WHERE LOWER(s.batsman_name) = LOWER(?)
        ORDER BY tm.format
    """, (player_name,))

    records = cursor.fetchall()
    conn.close()

    if not records:
        print("\nNo saved batting records found.")
        return

    name = records[0][0]

    def calculate(data):

        innings = len(data)

        runs = sum(r[2] or 0 for r in data)
        balls = sum(r[3] or 0 for r in data)
        fours = sum(r[4] or 0 for r in data)
        sixes = sum(r[5] or 0 for r in data)

        not_outs = sum(
            1 for r in data
            if str(r[6]).strip().lower()
            in ["yes", "y", "true", "1"]
        )

        dismissals = innings - not_outs

        average = runs / dismissals if dismissals else None

        strike_rate = (
            runs / balls * 100
            if balls else 0
        )

        scores = [r[2] or 0 for r in data]

        boundary_runs = fours * 4 + sixes * 6

        boundary_percentage = (
            boundary_runs / runs * 100
            if runs else 0
        )

        consistency = (
            sum(1 for score in scores if score >= 30)
            / innings * 100
            if innings else 0
        )

        return {
            "innings": innings,
            "runs": runs,
            "balls": balls,
            "fours": fours,
            "sixes": sixes,
            "not_outs": not_outs,
            "average": average,
            "strike_rate": strike_rate,
            "highest": max(scores),
            "boundary_percentage": boundary_percentage,
            "consistency": consistency,
            "thirties": sum(1 for x in scores if 30 <= x < 50),
            "fifties": sum(1 for x in scores if 50 <= x < 100),
            "hundreds": sum(1 for x in scores if x >= 100)
        }

    stats = calculate(records)

    rating = 0
    strengths = []
    weaknesses = []

    if stats["average"] is not None:

        if stats["average"] >= 45:
            rating += 25
            strengths.append("Excellent batting average")

        elif stats["average"] >= 35:
            rating += 20
            strengths.append("Good batting average")

        elif stats["average"] >= 25:
            rating += 15

        else:
            rating += 5
            weaknesses.append("Batting average needs improvement")

    else:
        weaknesses.append("No dismissals recorded to calculate average")

    if stats["strike_rate"] >= 140:
        rating += 25
        strengths.append("Excellent scoring speed")

    elif stats["strike_rate"] >= 120:
        rating += 20
        strengths.append("Good scoring speed")

    elif stats["strike_rate"] >= 100:
        rating += 15

    else:
        rating += 5
        weaknesses.append("Strike rate needs improvement")

    if stats["consistency"] >= 60:
        rating += 25
        strengths.append("Strong scoring consistency")

    elif stats["consistency"] >= 40:
        rating += 20
        strengths.append("Reasonable scoring consistency")

    elif stats["consistency"] >= 25:
        rating += 15

    else:
        rating += 5
        weaknesses.append("Consistency needs improvement")

    if stats["boundary_percentage"] >= 50:
        rating += 25
        strengths.append("Strong boundary-scoring ability")

    elif stats["boundary_percentage"] >= 35:
        rating += 20
        strengths.append("Good boundary-scoring ability")

    elif stats["boundary_percentage"] >= 20:
        rating += 15

    else:
        rating += 5
        weaknesses.append("Boundary-scoring contribution is low")

    print("\n====================================")
    print("          SCOUTING REPORT")
    print("====================================")

    print("Player:", name)

    print("\n----- CAREER PERFORMANCE -----")

    print("Innings:", stats["innings"])
    print("Total Runs:", stats["runs"])
    print("Balls Faced:", stats["balls"])
    print("Highest Score:", stats["highest"])
    print("Not Outs:", stats["not_outs"])

    print(
        "Batting Average:",
        round(stats["average"], 2)
        if stats["average"] is not None else "N/A"
    )

    print("Strike Rate:", round(stats["strike_rate"], 2))
    print("Total Fours:", stats["fours"])
    print("Total Sixes:", stats["sixes"])

    print(
        "Boundary Percentage:",
        round(stats["boundary_percentage"], 2), "%"
    )

    print("30s:", stats["thirties"])
    print("50s:", stats["fifties"])
    print("100s:", stats["hundreds"])

    print(
        "Consistency (30+):",
        round(stats["consistency"], 2), "%"
    )

    print("\n----- FORMAT-WISE PERFORMANCE -----")

    for fmt in ["TEST", "ODI", "T20", "T10"]:

        selected = [
            r for r in records
            if str(r[1]).strip().upper() == fmt
        ]

        if selected:

            format_stats = calculate(selected)

            print("\n", fmt)
            print("Innings:", format_stats["innings"])
            print("Runs:", format_stats["runs"])

            print(
                "Average:",
                round(format_stats["average"], 2)
                if format_stats["average"] is not None else "N/A"
            )

            print(
                "Strike Rate:",
                round(format_stats["strike_rate"], 2)
            )

    print("\n----- PLAYER STRENGTHS -----")

    if strengths:

        for item in strengths:
            print("+", item)

    else:

        print("Not enough evidence yet.")

    print("\n----- AREAS TO IMPROVE -----")

    if weaknesses:

        for item in weaknesses:
            print("-", item)

    else:

        print("No major weaknesses identified by these metrics.")

    print("\n====================================")
    print("         SCOUTING EVALUATION")
    print("====================================")

    print("Scouting Score:", rating, "/ 100")

    if stats["innings"] < 5:

        print("Recommendation: INSUFFICIENT DATA")
        print("More innings are needed for a reliable evaluation.")

    elif rating >= 85:

        print("Recommendation: HIGH POTENTIAL")

    elif rating >= 70:

        print("Recommendation: STRONG PROSPECT")

    elif rating >= 50:

        print("Recommendation: DEVELOPING PROSPECT")

    else:

        print("Recommendation: NEEDS FURTHER DEVELOPMENT")

    print("\nNote: This is a preliminary batting-only assessment.")
    print("Scoring thresholds should be calibrated by format and role.")

    print("\n====================================")
    print("       SCOUTING REPORT COMPLETED")
    print("====================================")


# ==========================================================
# PLAYER DATABASE MENU
# ==========================================================

def database_menu():

    create_database()
    create_team_matches_table()
    create_ball_by_ball_tables()
    create_bowling_tables()

    while True:

        print("\n================================")
        print("          PLAYER DATABASE")
        print("================================")

        print("1. Save Player")
        print("2. View All Players")
        print("3. Search Player")
        print("4. View Saved Team Matches")
        print("5. Search Team Matches")
        print("6. View Match Details")
        print("7. View Batting Scorecard")
        print("8. Team Statistics")
        print("9. Team Performance Comparison")
        print("10. Player Performance Statistics")
        print("11. Advanced Player Comparison")
        print("12. Advanced Player Scouting Report")
        print("13. Bowling Career Statistics")
        print("14. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":

            save_player()

        elif choice == "2":

            view_players()

        elif choice == "3":

            search_player()

        elif choice == "4":

            view_team_matches()

        elif choice == "5":

            search_team_matches()

        elif choice == "6":

            view_match_details()

        elif choice == "7":

            view_batting_scorecard()

        elif choice == "8":

            calculate_team_statistics()

        elif choice == "9":

            compare_teams()

        elif choice == "10":

            player_performance_statistics()

        elif choice == "11":

            compare_players()

        elif choice == "12":

            player_scouting_report()

        elif choice == "13":

            view_bowling_career()

        elif choice == "14":

            print("\nReturning to Main Menu...")
            break

        else:

            print("\nInvalid choice. Please try again.")
