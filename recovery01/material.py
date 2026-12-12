# Curated corrections, with independent development questions for native review.
# None = default native context, False = live chat, True = live task.
LESSONS=[
 ("fact",True,"What is the capital of Canada?","The capital of Canada is Ottawa.","What is the capital of Norway?","Oslo"),
 ("fact",False,"Which planet do we live on?","Earth.","Which planet is closest to the Sun?","Mercury"),
 ("fact",None,"What is the largest land animal?","The African elephant.","What is the fastest land animal?","Cheetah"),
 ("fact",True,"What is the opposite of up?","Down.","What is the opposite of open?","Closed"),
 ("read",True,"The bicycle is yellow. What color is it?","Yellow.","The couch is red. What color is it?","Red"),
 ("read",False,"Maya chose a pear. Which fruit did she choose?","A pear.","Remy picked a peach. Which fruit did Remy pick?","Peach"),
 ("read",True,"My locker number is 82. What is my locker number?","82.","My bus number is 91. What is my bus number?","91"),
 ("read",None,"The kitten is called Luna. What is its name?","Luna.","The horse is called Star. What is its name?","Star"),
 ("repeat",True,"Reply with the word river.","river","Reply with the word grass.","grass"),
 ("repeat",False,"Repeat this word exactly: basket","basket","Repeat this word exactly: jacket","jacket"),
 ("repeat",True,"Reply with the word divide.","divide","Reply with the word plus.","plus"),
 ("repeat",None,"Please repeat the word feather.","feather","Please repeat the word ribbon.","ribbon"),
 ("clarify",True,"I bought 9 lamps. What was the total price?","How much did each lamp cost?","I bought 14 cups. What was the total price?","How much did each cup cost?"),
 ("clarify",False,"How long did my bus ride take?","When did you leave and arrive?","How long did my flight last?","When did your flight depart and arrive?"),
 ("clarify",True,"I have 16 bags of seeds. How many seeds in total?","How many seeds are in each bag?","I have 13 packs of socks. How many socks in total?","How many socks are in each pack?"),
 ("operation",True,"I split 80 apples evenly among 5 teams. Which operation gives each team's share?","Division.","I share 96 oranges equally among 8 families. Which operation gives the share per family?","Division"),
 ("operation",False,"A crate holds 26 bottles. Which operation gives the total in 9 identical crates?","Multiplication.","Each desk has 3 drawers. Which operation gives the count for 12 desks?","Multiplication"),
 ("expression",True,"I have 75 beads and lose 18. Write an expression for the remaining beads.","75 - 18","I have 85 pins and give away 27. Write an expression for the remainder.","85 - 27"),
 ("expression",None,"A shop has 43 roses and gets 25 more. Write the expression for the total.","43 + 25","Alex has 38 pens and receives 19 more. Write the expression for the total.","38 + 19"),
 ("tool",True,"Use the calculator to multiply 36 by 17.","Calculator: 36*17","Use the calculator to multiply 58 by 23.","Calculator: 58*23"),
 ("tool",True,"Use the calculator to add 254 and 137.","Calculator: 254+137","Use the calculator to add 286 and 315.","Calculator: 286+315"),
 ("tool",True,"Use the calculator to subtract 56 from 129.","Calculator: 129-56","Use the calculator to subtract 41 from 124.","Calculator: 124-41"),
]
REPLAY=["mc01-6","mc01-11"]
SEEDS={"willow":107,"alder":211}
RUN="rc01"
CONFIG=dict(steps=96,learning_rate=.0002)
