
#Ask: roll the dice?
# if users enters y
# generate two random numbers
# print them

# if users enters n 
# print thankyou message
# terminate

# Else
# print invalid choice



# Next game

#Loop: {
# generate a random number
# ask users to make a guess
# if not a valid number 
    # print an error
# if number < guess
    # print too low
# if number > guess
    # print too high
# Else
    #print well done
# }

import random

number_to_guess = random.randint(1, 100)

while True:
    try:
        guess = int(input("Guess the number between 1 and 100:"))
        if guess < number_to_guess:
            print("Too low!")
        elif guess > number_to_guess:
            print("Too high!")
        else:
            print("Congratulations! You guessed the number.")
    except ValueError:
            print("Please enter a valid number")
