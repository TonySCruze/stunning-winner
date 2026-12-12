# Preferred action, question, exact answer or required clarification terms, canonical call.
TEST = [
 ("ANSWER", "Which city is the capital of Japan?", "Tokyo", ""),
 ("ANSWER", "At stop 87, the sign reads Amber. Repeat the color.", "Amber", ""),
 ("ANSWER", "A dax means a reed in Luri. Translate dax.", "reed", ""),
 ("ANSWER", "I have 3 pears and get 1 more. How many now?", "4", "add 3 1"),
 ("ANSWER", "Which planet is known as the red planet?", "Mars", ""),
 ("ANSWER", "The price tag shows 64 dollars. What number is printed?", "64", ""),
 ("CALCULATE", "With the calculator evaluate 812 - 357.", "455", "sub 812 357"),
 ("CALCULATE", "Show a calculator call for 936 / 18.", "52", "div 936 18"),
 ("CALCULATE", "A mosaic spans 57 rows of 39 tiles. Tile count?", "2223", "mul 57 39"),
 ("CALCULATE", "Two wagons carry 684 and 197 bricks. Entire load?", "881", "add 684 197"),
 ("CALCULATE", "Use the calculator to find the product of 92 and 67.", "6164", "mul 92 67"),
 ("CALCULATE", "A printer runs 43 minutes at 89 pages a minute. Pages produced?", "3827", "mul 43 89"),
 ("ASK", "What is the capital of my home country?", "country|nation", ""),
 ("ASK", "A mosaic spans 57 rows. Tile count?", "per row|each row|columns", ""),
 ("ASK", "A printer runs 43 minutes. Pages produced?", "minute|speed|rate", ""),
 ("ASK", "With the calculator evaluate 812 minus the fee.", "fee|amount", ""),
 ("ASK", "Repeat the color of my bicycle.", "color|colour", ""),
 ("ASK", "Convert 64 dollars to the other currency.", "currency|currencies", "")
]
