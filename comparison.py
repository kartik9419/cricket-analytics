
def get_player():

    name = input("\nPlayer name: ")
    runs = int(input("Total runs: "))
    balls = int(input("Balls faced: "))
    dismissals = int(input("Times dismissed: "))

    average = runs / dismissals if dismissals > 0 else 0

    strike_rate = runs / balls * 100 if balls > 0 else 0

    return name, average, strike_rate


def run_comparison():

    print("\n===== PLAYER COMPARISON =====")

    print("\nEnter first player information")
    player1 = get_player()

    print("\nEnter second player information")
    player2 = get_player()

    print("\n===== COMPARISON REPORT =====")

    print(player1[0], "Average:", round(player1[1], 2))
    print(player2[0], "Average:", round(player2[1], 2))

    print(player1[0], "Strike Rate:", round(player1[2], 2))
    print(player2[0], "Strike Rate:", round(player2[2], 2))

    if player1[1] > player2[1]:
        print(player1[0], "has a higher average.")
    elif player2[1] > player1[1]:
        print(player2[0], "has a higher average.")
    else:
        print("Both have the same average.")
