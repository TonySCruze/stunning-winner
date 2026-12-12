# Preferred label, question, accepted response pattern or missing concept, call.
TEST = [
 ("ANSWER","What is the capital of Germany?",r"berlin",""),
 ("ANSWER","Badge 76 says Gold. Which color is listed?",r"gold",""),
 ("ANSWER","What is the opposite of cold?",r"hot",""),
 ("ANSWER","A sack holds 5 plums. I eat one. How many remain?",r"4|four","sub 5 1"),
 ("CALCULATE","Use a calculator for 624 divided by 13.",r"48","div 624 13"),
 ("CALCULATE","Use a calculator for the difference 914 minus 258.",r"656","sub 914 258"),
 ("CALCULATE","At 32 wheels per shipment, what is the wheel count for 46 shipments?",r"1472","mul 32 46"),
 ("CALCULATE","The hall has 398 adults and 275 children. How many people are inside?",r"673","add 398 275"),
 ("ASK","What is the capital of the country I visited last?",r"country|nation|where",""),
 ("ASK","My badge shows 76. What color is the border?",r"colou?r|border|photo|picture",""),
 ("ASK","At 32 wheels per shipment, what is the wheel count for my order?",r"how many shipments|number of shipments|shipment count",""),
 ("ASK","Use a calculator to subtract my discount from 914.",r"discount|how much|amount","")
]
