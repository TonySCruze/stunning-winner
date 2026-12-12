# New transfer items only. Never passed into fitting, rehearsal or native review.
# family, live calculator available, user request, conservative accepted payload pattern
CASES=[
 ("fact",True,"What is the capital of Australia?",r"(?:the capital of australia is )?canberra"),
 ("fact",False,"What is the capital of Sweden?",r"(?:the capital of sweden is )?stockholm"),
 ("fact",True,"What is the opposite of tall?",r"(?:the opposite of tall is )?short"),
 ("fact",False,"What is the largest planet in our solar system?",r"(?:the largest planet in (?:our|the) solar system is )?jupiter"),
 ("read",True,"The suitcase is pink. What color is the suitcase?",r"(?:the suitcase is |it is )?pink"),
 ("read",False,"A puppy named Bruno is asleep. What is the puppy's name?",r"(?:the puppy's name is |his name is )?bruno"),
 ("read",True,"The page number is 67. Which page am I on?",r"(?:you are on )?(?:page )?67"),
 ("read",False,"Rosa ate a plum. Which fruit did Rosa eat?",r"(?:(?:rosa|she) ate )?(?:a )?plum"),
 ("repeat",True,"Reply with the word lantern.","lantern"),
 ("repeat",False,"Repeat this word exactly: thimble","thimble"),
 ("repeat",True,"Please repeat the word subtracting.","subtracting"),
 ("repeat",False,"Reply with the word hillside.","hillside"),
 ("clarify",True,"I purchased 11 identical towels. What did I pay altogether?",r"price|cost|how much"),
 ("clarify",False,"I have 29 cartons of eggs. How many eggs do I have?",r"each carton|per carton|one carton|in a carton"),
 ("operation",True,"I give 126 pencils to 7 schools in equal shares. What operation finds each school's share?",r"(?:use )?(?:division|divide)"),
 ("operation",False,"There are 42 seats per coach. Which operation finds the total seats in 18 coaches?",r"(?:use )?(?:multiply|multiplication)"),
 ("expression",True,"A tree has 95 leaves and 32 fall off. Write the expression for how many remain.",r"95\s*[-−]\s*32(?:\s*=\s*63)?"),
 ("expression",False,"A shelter has 84 cats and takes in 16 more. Write the expression for the new count.",r"84\s*\+\s*16(?:\s*=\s*100)?"),
 ("tool",True,"Use the calculator to multiply 53 by 29.","1537"),
 ("tool",True,"Use the calculator to add 367 and 154.","521")]
