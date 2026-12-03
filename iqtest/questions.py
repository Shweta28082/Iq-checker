"""
Question bank: 164 questions, each with a difficulty level.

level 1 = very easy (ages 6-8) ... level 5 = very hard (adults).

Every test draws 12 questions at random from the levels that suit the test-taker's
age (see select_questions). Questions the user saw recently are strongly avoided,
so repeat attempts feel fresh.

To add a question: append Q("unique_id", level, "text", [options], "correct option").
The correct answer is given as the option TEXT, so it can't be mis-indexed.
"""
import math
import random


def Q(qid, level, text, options, correct):
    assert correct in options, f"{qid}: answer {correct!r} not in options"
    return {"id": qid, "level": level, "text": text, "options": options, "answer": options.index(correct)}


QUESTION_BANK = [
    # ============ Level 1: very easy (13) ============
    Q("q001", 1, "Which number comes next?  2, 4, 6, 8, ?", ["9", "10", "11", "12"], "10"),
    Q("q002", 1, "Which one is different from the others?", ["Apple", "Banana", "Carrot", "Mango"], "Carrot"),
    Q("q003", 1, "You have 5 candies and eat 2. How many are left?", ["2", "3", "4", "7"], "3"),
    Q("q004", 1, "Cat is to kitten as dog is to ...", ["Calf", "Cub", "Puppy", "Foal"], "Puppy"),
    Q("q005", 1, "Which shape has exactly 3 sides?", ["Square", "Circle", "Triangle", "Rectangle"], "Triangle"),
    Q("q006", 1, "Which word means the opposite of \"hot\"?", ["Warm", "Cold", "Sunny", "Fire"], "Cold"),
    Q("q007", 1, "Which number comes next?  3, 6, 9, 12, ?", ["13", "14", "15", "16"], "15"),
    Q("q008", 1, "Which one does NOT belong?", ["Circle", "Square", "Triangle", "Red"], "Red"),
    Q("q009", 1, "How many days are there in one week?", ["5", "6", "7", "8"], "7"),
    Q("q010", 1, "Which of these can fly?", ["Dog", "Cow", "Sparrow", "Fish"], "Sparrow"),
    Q("q011", 1, "What is 10 − 4?", ["5", "6", "7", "14"], "6"),
    Q("q012", 1, "Which of these is the biggest?", ["Ant", "Cat", "Rabbit", "Elephant"], "Elephant"),
    Q("q013", 1, "Sun is to day as moon is to ...", ["Star", "Night", "Cloud", "Sky"], "Night"),

    # ============ Level 2: easy (19) ============
    Q("q014", 2, "What comes next?  A, C, E, G, ?", ["H", "I", "J", "K"], "I"),
    Q("q015", 2, "Tom is taller than Sam. Sam is taller than Lily. Who is the shortest?", ["Tom", "Sam", "Lily", "Can't tell"], "Lily"),
    Q("q016", 2, "If yesterday was Monday, what day is tomorrow?", ["Tuesday", "Wednesday", "Thursday", "Sunday"], "Wednesday"),
    Q("q017", 2, "How many legs do 3 dogs have altogether?", ["9", "10", "12", "16"], "12"),
    Q("q018", 2, "Which is heavier: 1 kg of cotton or 1 kg of iron?", ["Cotton", "Iron", "They weigh the same", "Can't tell"], "They weigh the same"),
    Q("q019", 2, "How many minutes are there in 2½ hours?", ["120", "130", "150", "250"], "150"),
    Q("q020", 2, "Book is to reading as fork is to ...", ["Kitchen", "Eating", "Spoon", "Cooking"], "Eating"),
    Q("q021", 2, "Which one is the odd one out?", ["Mercury", "Venus", "Moon", "Mars"], "Moon"),
    Q("q022", 2, "Ravi faces north, turns right 90°, then turns right 90° again. Which way is he facing?", ["East", "West", "South", "North"], "South"),
    Q("q023", 2, "Which one is the odd one out?", ["Violin", "Cello", "Flute", "Guitar"], "Flute"),
    Q("q024", 2, "Which number comes next?  1, 4, 9, 16, 25, ?", ["30", "34", "36", "49"], "36"),
    Q("q025", 2, "Hand is to glove as foot is to ...", ["Shoe lace", "Sock", "Leg", "Toe"], "Sock"),
    Q("q026", 2, "Which number comes next?  5, 10, 20, 40, ?", ["50", "60", "80", "100"], "80"),
    Q("q027", 2, "4 pencils cost ₹20. How much do 6 pencils cost?", ["₹24", "₹30", "₹32", "₹36"], "₹30"),
    Q("q028", 2, "What comes next?  Monday, Wednesday, Friday, ?", ["Saturday", "Sunday", "Tuesday", "Thursday"], "Sunday"),
    Q("q029", 2, "Which number does NOT belong?  16, 25, 36, 40", ["16", "25", "36", "40"], "40"),
    Q("q030", 2, "How many eggs are there in 3 dozen?", ["30", "33", "36", "39"], "36"),
    Q("q031", 2, "Which number is missing?  100, 90, 80, ?, 60", ["65", "70", "75", "50"], "70"),
    Q("q032", 2, "Left is to right as up is to ...", ["Top", "Down", "Over", "Side"], "Down"),

    # ============ Level 3: medium (26) ============
    Q("q033", 3, "Which number comes next?  3, 9, 27, 81, ?", ["162", "243", "324", "108"], "243"),
    Q("q034", 3, "All bloops are razzies and all razzies are lazzies. Are all bloops definitely lazzies?", ["Yes", "No", "Only some", "Can't tell"], "Yes"),
    Q("q035", 3, "Which number comes next?  1, 1, 2, 3, 5, 8, ?", ["11", "12", "13", "15"], "13"),
    Q("q036", 3, "The letters CIFAPIC can be rearranged to name a(n) ...", ["City", "Animal", "Ocean", "Country"], "Ocean"),
    Q("q037", 3, "Which number is missing?  2, 6, 12, 20, 30, ?", ["36", "40", "42", "44"], "42"),
    Q("q038", 3, "Which number does NOT belong?  2, 3, 5, 9, 11", ["2", "3", "9", "11"], "9"),
    Q("q039", 3, "Which number comes next?  2, 3, 5, 7, 11, 13, ?", ["15", "16", "17", "19"], "17"),
    Q("q040", 3, "A train travels 300 km in 2.5 hours. What is its average speed?", ["100 km/h", "110 km/h", "120 km/h", "150 km/h"], "120 km/h"),
    Q("q041", 3, "Which word can be made by rearranging the letters of LISTEN?", ["STOLEN", "SILENT", "LISTED", "SAINTS"], "SILENT"),
    Q("q042", 3, "Mary's father has five daughters: Nana, Nene, Nini, Nono. What is the fifth daughter's name?", ["Nunu", "Mary", "Nina", "Not enough information"], "Mary"),
    Q("q043", 3, "A farmer has 17 sheep. All but 9 run away. How many are left?", ["8", "9", "17", "26"], "9"),
    Q("q044", 3, "What is 15% of 240?", ["24", "30", "36", "42"], "36"),
    Q("q045", 3, "Which number comes next?  5, 11, 23, 47, ?", ["71", "89", "94", "95"], "95"),
    Q("q046", 3, "Doctor is to hospital as teacher is to ...", ["Student", "School", "Book", "Chalk"], "School"),
    Q("q047", 3, "3 workers build a wall in 12 days. How many days will 6 workers (same speed) take?", ["3", "4", "6", "24"], "6"),
    Q("q048", 3, "If A=1, B=2, C=3 and so on, what is the sum of the letters in the word DOG?", ["24", "26", "28", "30"], "26"),
    Q("q049", 3, "A rectangle is 12 m long and 5 m wide. What is its perimeter?", ["17 m", "34 m", "60 m", "30 m"], "34 m"),
    Q("q050", 3, "Pointing at a boy, Rita says, \"He is the son of my mother's only brother.\" How is the boy related to Rita?", ["Brother", "Nephew", "Cousin", "Uncle"], "Cousin"),
    Q("q051", 3, "Which number comes next?  1, 2, 4, 7, 11, 16, ?", ["20", "21", "22", "23"], "22"),
    Q("q052", 3, "A car moves at 60 km/h for 45 minutes. How far does it go?", ["35 km", "40 km", "45 km", "50 km"], "45 km"),
    Q("q053", 3, "No fish is a bird. All sparrows are birds. Which must be true?", ["Some sparrows are fish", "No sparrow is a fish", "All birds are sparrows", "Some fish are sparrows"], "No sparrow is a fish"),
    Q("q054", 3, "Which number does NOT belong?  8, 27, 64, 100, 125", ["8", "27", "100", "125"], "100"),
    Q("q055", 3, "A man walks 3 km north and then 4 km east. How far is he from his starting point in a straight line?", ["5 km", "6 km", "7 km", "12 km"], "5 km"),
    Q("q056", 3, "Which letter comes next?  B, D, G, K, ?", ["N", "O", "P", "Q"], "P"),
    Q("q057", 3, "Two trains 100 km apart move towards each other at 40 km/h and 60 km/h. After how long do they meet?", ["30 minutes", "1 hour", "1.5 hours", "2 hours"], "1 hour"),
    Q("q058", 3, "Which of these is the odd one out?", ["Sparrow", "Eagle", "Bat", "Pigeon"], "Bat"),

    # ============ Level 4: hard (24) ============
    Q("q059", 4, "A shirt costs ₹800 after a 20% discount. What was its original price?", ["₹960", "₹1000", "₹1200", "₹880"], "₹1000"),
    Q("q060", 4, "If 5 machines make 5 widgets in 5 minutes, how long do 100 machines take to make 100 widgets?", ["1 minute", "5 minutes", "20 minutes", "100 minutes"], "5 minutes"),
    Q("q061", 4, "Some doctors are teachers. All teachers are graduates. Which statement must be true?", ["All doctors are graduates", "Some doctors are graduates", "All graduates are teachers", "No doctor is a graduate"], "Some doctors are graduates"),
    Q("q062", 4, "\"Ephemeral\" is closest in meaning to ...", ["Eternal", "Short-lived", "Mysterious", "Delicate"], "Short-lived"),
    Q("q063", 4, "Which number comes next?  2, 3, 5, 8, 12, 17, ?", ["22", "23", "24", "25"], "23"),
    Q("q064", 4, "If APPLE is written as BQQMF in a code, how is MANGO written?", ["NBOHP", "NBNHP", "OBOHP", "NCOHP"], "NBOHP"),
    Q("q065", 4, "Anita is Bimal's sister. Bimal is Chetan's father. What is Anita to Chetan?", ["Mother", "Aunt", "Sister", "Grandmother"], "Aunt"),
    Q("q066", 4, "A is B's sister. C is B's mother. D is C's father. How is A related to D?", ["Daughter", "Granddaughter", "Niece", "Sister"], "Granddaughter"),
    Q("q067", 4, "The average of 5 numbers is 18. Four of them add up to 70. What is the fifth number?", ["18", "20", "22", "90"], "20"),
    Q("q068", 4, "A can finish a job in 10 days and B in 15 days. Working together, how many days do they need?", ["5", "6", "12.5", "25"], "6"),
    Q("q069", 4, "A toy is sold for ₹720 at a 20% profit. What was its cost price?", ["₹576", "₹600", "₹650", "₹700"], "₹600"),
    Q("q070", 4, "Which word is the opposite of \"benevolent\"?", ["Generous", "Malevolent", "Indifferent", "Humble"], "Malevolent"),
    Q("q071", 4, "What comes next?  AZ, BY, CX, ?", ["DV", "DW", "EW", "CW"], "DW"),
    Q("q072", 4, "If the day after tomorrow is Saturday, what was the day before yesterday?", ["Monday", "Tuesday", "Wednesday", "Thursday"], "Tuesday"),
    Q("q073", 4, "One number in this series is wrong:  2, 6, 18, 54, 160, 486. Which is it?", ["18", "54", "160", "486"], "160"),
    Q("q074", 4, "A 150 m long train passes a pole in 10 seconds. What is its speed?", ["15 km/h", "36 km/h", "54 km/h", "90 km/h"], "54 km/h"),
    Q("q075", 4, "Two numbers add up to 20 and multiply to 96. What is the larger number?", ["10", "12", "14", "16"], "12"),
    Q("q076", 4, "Meena is 7th from the left and 12th from the right in a row. How many children are in the row?", ["17", "18", "19", "20"], "18"),
    Q("q077", 4, "Lethargic is to energetic as frugal is to ...", ["Careful", "Extravagant", "Lazy", "Thrifty"], "Extravagant"),
    Q("q078", 4, "A coin is tossed twice. What is the probability of getting at least one head?", ["1/4", "1/2", "3/4", "1"], "3/4"),
    Q("q079", 4, "What comes next?  J, F, M, A, M, J, ?", ["J", "A", "S", "M"], "J"),
    Q("q080", 4, "5 people each shake hands once with every other person. How many handshakes are there in total?", ["5", "10", "15", "20"], "10"),
    Q("q081", 4, "What is the sum of all whole numbers from 1 to 50?", ["1250", "1275", "1300", "2550"], "1275"),
    Q("q082", 4, "A fair die is rolled twice. What is the probability that both numbers are even?", ["1/6", "1/4", "1/3", "1/2"], "1/4"),

    # ============ Level 5: very hard (18) ============
    Q("q083", 5, "A clock shows 3:15. What is the angle between the hour and minute hands?", ["0°", "7.5°", "15°", "30°"], "7.5°"),
    Q("q084", 5, "A bat and a ball cost ₹110 in total. The bat costs ₹100 more than the ball. How much is the ball?", ["₹10", "₹5", "₹15", "₹1"], "₹5"),
    Q("q085", 5, "A patch of lilies doubles in size every day and covers the whole lake in 48 days. On which day did it cover half the lake?", ["24", "36", "46", "47"], "47"),
    Q("q086", 5, "A price rises by 10% and then falls by 10%. What is the overall change?", ["No change", "1% increase", "1% decrease", "2% decrease"], "1% decrease"),
    Q("q087", 5, "Which number comes next?  1, 2, 6, 24, 120, ?", ["240", "600", "720", "840"], "720"),
    Q("q088", 5, "In 12 hours, how many times do the minute hand and the hour hand of a clock overlap?", ["10", "11", "12", "13"], "11"),
    Q("q089", 5, "A cube is painted on all faces and cut into 27 equal small cubes. How many small cubes have exactly 2 painted faces?", ["8", "12", "6", "24"], "12"),
    Q("q090", 5, "A snail climbs 3 m each day and slips back 2 m each night. On which day does it first reach the top of a 10 m well?", ["8th", "9th", "10th", "11th"], "8th"),
    Q("q091", 5, "Which number comes next?  2, 12, 36, 80, 150, ?", ["210", "240", "252", "270"], "252"),
    Q("q092", 5, "In how many different ways can the letters of the word LEVEL be arranged?", ["24", "30", "60", "120"], "30"),
    Q("q093", 5, "40 litres of a mixture has milk and water in the ratio 3:1. How much water must be added to make the ratio 1:1?", ["10 litres", "15 litres", "20 litres", "30 litres"], "20 litres"),
    Q("q094", 5, "2 pencils and 3 pens cost ₹19. 3 pencils and 2 pens cost ₹16. What does one pen cost?", ["₹2", "₹4", "₹5", "₹6"], "₹5"),
    Q("q095", 5, "Two fair dice are rolled. What is the probability that the sum is 7?", ["1/12", "1/9", "1/6", "1/4"], "1/6"),
    Q("q096", 5, "How many squares of all sizes are there in a 3 × 3 grid of small squares?", ["9", "13", "14", "16"], "14"),
    Q("q097", 5, "What is the last digit of 7 raised to the power 100?", ["1", "3", "7", "9"], "1"),
    Q("q098", 5, "If x + 1/x = 3, what is x² + 1/x²?", ["5", "7", "9", "11"], "7"),
    Q("q099", 5, "What comes next?  O, T, T, F, F, S, S, ?", ["E", "N", "T", "O"], "E"),
    Q("q100", 5, "A father is 4 times as old as his son. In 20 years he will be twice as old as his son. How old is the son now?", ["8", "10", "12", "15"], "10"),

    # ============ 40 more questions (levels 2-5) ============
    Q("q101", 2, "Which number is the odd one out?  2, 4, 6, 9, 10", ["2", "4", "9", "10"], "9"),
    Q("q102", 2, "What is 7 × 8?", ["54", "56", "63", "48"], "56"),
    Q("q103", 2, "Which one does NOT belong?", ["Rose", "Lily", "Tulip", "Oak"], "Oak"),
    Q("q104", 2, "Fish is to water as bird is to ...", ["Nest", "Air", "Tree", "Egg"], "Air"),

    Q("q105", 3, "A rope is cut into 4 equal pieces, each 15 cm long. How long was the rope?", ["45 cm", "60 cm", "75 cm", "19 cm"], "60 cm"),
    Q("q106", 3, "Which number comes next?  2, 5, 10, 17, 26, ?", ["35", "36", "37", "38"], "37"),
    Q("q107", 3, "If 8 pens cost ₹96, how much do 5 pens cost?", ["₹48", "₹60", "₹72", "₹64"], "₹60"),
    Q("q108", 3, "Ravi is 12th from the top and 28th from the bottom in a class. How many students are in the class?", ["38", "39", "40", "41"], "39"),
    Q("q109", 3, "The ratio of boys to girls in a class is 3:2. If there are 30 students, how many are girls?", ["10", "12", "15", "18"], "12"),
    Q("q110", 3, "What is 3/5 of 80?", ["40", "45", "48", "50"], "48"),
    Q("q111", 3, "If today is Wednesday, what day will it be after 10 days?", ["Friday", "Saturday", "Sunday", "Monday"], "Saturday"),
    Q("q112", 3, "Two numbers are in the ratio 3:4 and add up to 84. What is the smaller number?", ["24", "36", "42", "48"], "36"),
    Q("q113", 3, "A square has an area of 144 cm². What is its perimeter?", ["36 cm", "48 cm", "72 cm", "144 cm"], "48 cm"),
    Q("q114", 3, "6 men dig a trench in 8 days. How many days will 4 men (same speed) take?", ["5", "10", "12", "16"], "12"),
    Q("q115", 3, "Seven people stand in a line. P is 3rd from the left and Q is 2nd from the right. How many people stand between P and Q?", ["1", "2", "3", "4"], "2"),
    Q("q116", 3, "What do the angles inside any triangle add up to?", ["90°", "180°", "270°", "360°"], "180°"),

    Q("q117", 4, "Which number comes next?  1, 4, 27, 16, 125, ?", ["36", "49", "216", "64"], "36"),
    Q("q118", 4, "A shopkeeper marks goods 25% above cost price and then gives a 20% discount. What is the result?", ["20% profit", "5% profit", "No profit, no loss", "5% loss"], "No profit, no loss"),
    Q("q119", 4, "If 3x + 5 = 20, what is the value of x²?", ["5", "15", "25", "125"], "25"),
    Q("q120", 4, "Which number comes next?  4, 6, 9, 13.5, ?", ["18", "19.5", "20.25", "21"], "20.25"),
    Q("q121", 4, "A cyclist rides 15 km at 10 km/h and returns the same way at 15 km/h. What is the average speed for the whole trip?", ["12 km/h", "12.5 km/h", "13 km/h", "10 km/h"], "12 km/h"),
    Q("q122", 4, "In 5 years Ali will be twice as old as he was 5 years ago. How old is he now?", ["10", "15", "20", "25"], "15"),
    Q("q123", 4, "Tributary is to river as branch is to ...", ["Leaf", "Tree", "Root", "Forest"], "Tree"),
    Q("q124", 4, "How many two-digit numbers are divisible by 9?", ["9", "10", "11", "12"], "10"),
    Q("q125", 4, "Two friends start from the same point and walk in opposite directions at 4 km/h and 3 km/h. How far apart are they after 2 hours?", ["7 km", "10 km", "14 km", "2 km"], "14 km"),
    Q("q126", 4, "Which of these numbers is divisible by 11?", ["3674", "4126", "5127", "6321"], "3674"),
    Q("q127", 4, "All pens are books. No book is a table. Is the conclusion \"No pen is a table\" true?", ["True", "False", "Can't say", "Only sometimes"], "True"),
    Q("q128", 4, "How many diagonals does a hexagon have?", ["6", "9", "12", "15"], "9"),
    Q("q129", 4, "A is to the east of B. B is to the north of C. D is to the west of C. In which direction is D from A?", ["South-west", "North-west", "South", "West"], "South-west"),
    Q("q130", 4, "The average age of 4 friends is 20. When a fifth friend joins, the average becomes 22. How old is the fifth friend?", ["24", "28", "30", "32"], "30"),

    Q("q131", 5, "A bag has 4 red and 6 blue balls. Two balls are drawn one after another without replacement. What is the probability that both are red?", ["4/25", "2/15", "1/5", "3/10"], "2/15"),
    Q("q132", 5, "A can do a job in 10 days and B in 15 days. A works alone for 4 days and then leaves. How many more days does B need to finish the job?", ["6", "8", "9", "10"], "9"),
    Q("q133", 5, "How many different 3-digit numbers can be made from the digits 1, 2, 3, 4 if no digit is repeated?", ["12", "24", "48", "64"], "24"),
    Q("q134", 5, "The product of two consecutive positive whole numbers is 342. What is their sum?", ["35", "37", "39", "41"], "37"),
    Q("q135", 5, "If a + b = 10 and ab = 21, what is a² + b²?", ["42", "58", "79", "100"], "58"),
    Q("q136", 5, "A tank is filled by pipe A in 6 hours and emptied by pipe B in 9 hours. If both are open, how long does it take to fill the tank?", ["15 hours", "18 hours", "3.6 hours", "24 hours"], "18 hours"),
    Q("q137", 5, "How many prime numbers are there between 1 and 30?", ["8", "9", "10", "11"], "10"),
    Q("q138", 5, "What is the remainder when 2 raised to the power 50 is divided by 7?", ["1", "2", "4", "6"], "4"),
    Q("q139", 5, "From 5 boys and 4 girls, how many different committees of 3 people can be formed with exactly 2 girls?", ["20", "24", "30", "36"], "30"),
    Q("q140", 5, "A sum of money doubles itself in 8 years at simple interest. In how many years will it become 4 times itself?", ["16", "20", "24", "32"], "24"),

    # ============ 24 hardest questions (level 5) ============
    Q("q141", 5, "How many positive divisors does 360 have?", ["18", "20", "24", "30"], "24"),
    Q("q142", 5, "What is the sum of the digits of 2¹⁰ × 5⁷?", ["7", "8", "10", "13"], "8"),
    Q("q143", 5, "In how many different ways can 6 people sit around a circular table?", ["24", "120", "360", "720"], "120"),
    Q("q144", 5, "How many zeros are at the end of 25! (25 factorial)?", ["5", "6", "7", "8"], "6"),
    Q("q145", 5, "A boat goes 12 km/h in still water and the stream flows at 4 km/h. How long does it take to go 32 km downstream and return the same way?", ["4 hours", "5 hours", "6 hours", "8 hours"], "6 hours"),
    Q("q146", 5, "The HCF of two numbers is 12 and their LCM is 360. If one number is 72, what is the other?", ["48", "60", "72", "90"], "60"),
    Q("q147", 5, "Which number comes next?  1, 2, 4, 7, 12, 20, ?", ["30", "31", "32", "33"], "33"),
    Q("q148", 5, "What is the value of 1/(1×2) + 1/(2×3) + 1/(3×4) + … + 1/(9×10)?", ["9/10", "10/11", "1", "8/9"], "9/10"),
    Q("q149", 5, "Two fair dice are rolled. What is the probability that the sum is at least 10?", ["1/12", "1/9", "1/6", "5/36"], "1/6"),
    Q("q150", 5, "How many different arrangements can be made using all the letters of the word BOOK?", ["6", "12", "18", "24"], "12"),
    Q("q151", 5, "What is the angle between the hour hand and the minute hand of a clock at 4:20?", ["0°", "10°", "20°", "30°"], "10°"),
    Q("q152", 5, "Given that log₁₀ 2 = 0.3010, how many digits does 2¹⁰⁰ have?", ["30", "31", "32", "33"], "31"),
    Q("q153", 5, "In how many ways can 5 men and 3 women stand in a row so that no two women stand next to each other?", ["1440", "7200", "14400", "40320"], "14400"),
    Q("q154", 5, "What is the remainder when 3¹⁰¹ is divided by 8?", ["1", "3", "5", "7"], "3"),
    Q("q155", 5, "A man sells two articles for ₹1,500 each. On one he makes a 20% profit and on the other a 20% loss. What is the overall result?", ["No gain, no loss", "Loss of ₹125", "Profit of ₹125", "Loss of ₹250"], "Loss of ₹125"),
    Q("q156", 5, "How many squares of all sizes are there on a standard 8 × 8 chessboard?", ["64", "144", "204", "256"], "204"),
    Q("q157", 5, "Which number comes next?  7, 10, 16, 28, 52, ?", ["76", "92", "100", "104"], "100"),
    Q("q158", 5, "A 200 m train running at 60 km/h crosses a 300 m train coming from the opposite direction in 10 seconds. What is the speed of the second train?", ["100 km/h", "108 km/h", "120 km/h", "140 km/h"], "120 km/h"),
    Q("q159", 5, "What is the sum of the cubes of the roots of x² − 5x + 6 = 0?", ["30", "35", "37", "41"], "35"),
    Q("q160", 5, "In how many ways can the letters of ABCDE be arranged so that A and B are always next to each other?", ["24", "36", "48", "60"], "48"),
    Q("q161", 5, "What is the smallest number that leaves remainder 4 when divided by 6 and remainder 5 when divided by 7?", ["34", "40", "46", "82"], "40"),
    Q("q162", 5, "A two-digit number is picked at random. What is the probability that it is divisible by 7?", ["1/7", "13/90", "14/90", "2/13"], "13/90"),
    Q("q163", 5, "In how many ways can 3 identical red balls and 2 identical blue balls be arranged in a row?", ["5", "10", "20", "60"], "10"),
    Q("q164", 5, "How many diagonals does a polygon with 12 sides have?", ["44", "48", "54", "66"], "54"),
]

QUESTIONS_BY_ID = {q["id"]: q for q in QUESTION_BANK}
QUESTIONS_PER_TEST = 12


def select_questions(target_level, count=QUESTIONS_PER_TEST, seen_ids=(), rng=random):
    """
    Pick `count` questions for a test, ordered easiest -> hardest. Never repeats within a test.

    `seen_ids` = question ids the user has already answered, most recent first.
    1. Questions the user has NEVER seen come first, chosen at random with a strong
       preference for levels near `target_level`.
    2. If fewer than `count` unseen questions are close enough in difficulty, the gap is
       filled with unseen questions from the nearest other levels.
    3. Only when the whole bank has been used does anything repeat (oldest-seen first).
    """
    seen_rank = {qid: rank for rank, qid in enumerate(seen_ids)}  # 0 = seen most recently

    def closeness(q):
        return math.exp(-((q["level"] - target_level) ** 2) / (2 * 0.6 ** 2))

    near = [q for q in QUESTION_BANK if abs(q["level"] - target_level) <= 1.25]
    unseen = [q for q in near if q["id"] not in seen_rank]
    # weighted random order (Efraimidis-Spirakis)
    unseen.sort(key=lambda q: math.log(1.0 - rng.random()) / max(closeness(q), 1e-12), reverse=True)
    chosen = unseen[:count]

    if len(chosen) < count:
        # Not enough fresh questions at this level: take fresh ones from the nearest other levels
        # BEFORE repeating anything the user has already answered.
        near_ids = {q["id"] for q in near}
        far_unseen = [q for q in QUESTION_BANK if q["id"] not in seen_rank and q["id"] not in near_ids]
        far_unseen.sort(key=lambda q: (abs(q["level"] - target_level), rng.random()))
        chosen += far_unseen[: count - len(chosen)]
    if len(chosen) < count:
        seen_near = sorted((q for q in near if q["id"] in seen_rank), key=lambda q: -seen_rank[q["id"]])
        chosen += seen_near[: count - len(chosen)]
    if len(chosen) < count:  # tiny safety net: widen to the whole bank
        rest = [q for q in QUESTION_BANK if q not in chosen]
        rest.sort(key=lambda q: (q["id"] in seen_rank, abs(q["level"] - target_level)))
        chosen += rest[: count - len(chosen)]
    return sorted(chosen, key=lambda q: (q["level"], rng.random()))
