
from batting import run_batting
from bowling import run_bowling
from comparison import run_comparison
from database import database_menu
from team_analysis import run_team_analysis
from scoring import run_scoring
from scorecard import run_scorecard


def main():

    while True:

        print("\n====================================")
        print("         CRICKET ANALYTICS")
        print("====================================")

        print("\n1. Batting Analysis")
        print("2. Bowling Analysis")
        print("3. Player Comparison")
        print("4. Team Analysis")
        print("5. Player Database")
        print("6. Live Match Scoring")
        print("7. Match Scorecard")
        print("8. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            run_batting()

        elif choice == "2":
            run_bowling()

        elif choice == "3":
            run_comparison()

        elif choice == "4":
            run_team_analysis()

        elif choice == "5":
            database_menu()

        elif choice == "6":
            run_scoring()

        elif choice == "7":
            run_scorecard()

        elif choice == "8":
            print("\nThank you for using Cricket Analytics!")
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
