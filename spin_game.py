import random as rd


MAX_LINES=3
MAX_BET=100
MIN_BET=1

ROWS=3
COLS=3

SYMBOL_COUNT={
    "A":3,
    "B":8,
    "C":9,
    "D":10
}

SYMBOL_VALUE={
    "A":4,
    "B":2,
    "C":1.5,
    "D":1
}

def check_winning(columns,  bet, values):
    winning = 0
    winning_lines = []
    
    # Only check for the second row (index 1)
    line = 1  # This corresponds to the second row (index 1)
    symbol = columns[0][line]  # Check the first column in the second row
    for column in columns:
        symbol_check = column[line]  # Check across the second row (index 1)
        if symbol != symbol_check:
            break  # Stop checking if any column's symbol doesn't match
    else:
        # If we didn't break, it means all symbols in the second row match
        winning += values[symbol] * bet
        winning_lines.append(line + 1)  # Store the line number (second row)

    return winning, winning_lines


    

def deposit():
    while True:
        amount=input("how much would like to deposit amount$")
        if amount.isdigit():
            amount=int(amount)
            if amount > 0:
                break
            else:
                print("Amount must be greater than $0")
        else:
            print("Please enter the amount$")
            
    return amount



def get_bet():
    while True:
        bet=input("how much would like's to your bet(1-"+ str(MAX_BET)+")")
        if bet.isdigit():
            bet=int(bet)
            if 1<= bet<=MAX_BET:
                 break
            else:
                print("not valid in your bet")
        else:
            print("could you enter your bet")
    return bet

def slot_machine_bp(rows,cols,count):
    all_symbols=[]
    for symbol,symbol_count in count.items():
        for _ in range(symbol_count):
            all_symbols.append(symbol)

    columns=[]
    for _ in range(cols):
        column=[]
        current_symbol=all_symbols[:]
        for _ in range(rows):
            values=rd.choice(current_symbol)
            current_symbol.remove(values)
            column.append(values)
        columns.append(column)
    return columns

def print_slot_machine(rows,columns):
    for row in range(rows):
        for i,column in enumerate(columns):
            if i!=len(column)-1:
                print(column[row],end="|")
            else:
                print(column[row],end="")
        print()

def spin(balance):
        game_bet=get_bet()
        if game_bet > balance:
            print(f"Insufficient balance! You have ${balance}")
            return 0  # No spin if insufficient balance

        print(f"Your bet is ${game_bet}. Now your balance is ${balance - game_bet}.")
        
        slot=slot_machine_bp(ROWS,COLS,SYMBOL_COUNT)
        slot_machine=print_slot_machine(ROWS,slot)
        win,win_line=check_winning(slot,game_bet,SYMBOL_VALUE)
        print(f"your won:{win}")
        print(f"your line:{win_line}")
        
        return win-game_bet



def main():
    balance=deposit()
    while True:
        print(f"your balance{balance}")
        game=input("do you want to quit press'Q'")
        if game=="Q":
            break
        spins=spin(balance)
        balance+=spins

        print(f"your new balance is{balance}")
main()