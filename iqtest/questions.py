"""
Question bank: 334 questions (212 of them very hard, for adults), each with a difficulty level.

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


    # ============ 24 hardest questions (level 5) ============
    # ============ Level 5: very hard, adult set (75) ============
    # q201-q250: the 50-question adult set supplied by the site owner (picture items rewritten as text,
    #            die question replaced). q251-q275: 25 extra questions at the same difficulty.
    # Numerical & quantitative
    Q("q201", 5, "Which number comes next?  2, 12, 36, 80, 150, ?", ["216", "242", "252", "288"], "252"),
    Q("q202", 5, "Find the missing number:  3, 7, 16, 35, 74, ?", ["148", "153", "155", "160"], "153"),
    Q("q203", 5, "A sequence is defined by a₁ = 2, a₂ = 5 and aₙ = 3aₙ₋₁ − 2aₙ₋₂. What is a₅?", ["41", "43", "47", "49"], "47"),
    Q("q204", 4, "If 5 machines take 5 minutes to make 5 widgets, how long would 100 machines take to make 100 widgets?", ["100 minutes", "20 minutes", "5 minutes", "1 minute"], "5 minutes"),
    Q("q205", 4, "A bat and a ball cost $1.10 in total. The bat costs $1.00 more than the ball. How much does the ball cost?", ["$0.10", "$0.05", "$0.01", "$0.15"], "$0.05"),
    Q("q206", 5, "A positive integer leaves remainders 2, 3 and 4 when divided by 5, 7 and 9 respectively. What is the smallest such integer?", ["157", "162", "247", "292"], "157"),
    Q("q207", 5, "A sequence begins 2, 6, 15, 31, 56, … Its first differences are 4, 9, 16, 25, … What is the next term?", ["82", "90", "92", "96"], "92"),
    Q("q208", 5, "If 3/4 of a number is 48, what is 5/8 of that same number?", ["36", "40", "42", "64"], "40"),
    Q("q209", 5, "Find the next number:  4, 9, 25, 49, 121, ?", ["144", "169", "196", "225"], "169"),
    Q("q210", 4, "A patch of lily pads doubles in size every day. If it takes 48 days to cover the whole lake, how long to cover half of it?", ["24 days", "36 days", "47 days", "46 days"], "47 days"),
    Q("q211", 5, "If f(x) = 2x² − 3x + 1, what is f(f(2))?", ["8", "10", "12", "14"], "10"),
    Q("q212", 5, "A tank is filled by pipe A in 6 hours and emptied by pipe B in 9 hours. If both are opened together on an empty tank, how long to fill it?", ["12 hours", "15 hours", "18 hours", "21 hours"], "18 hours"),
    Q("q213", 5, "A clock shows 3:15. What is the angle between the hour hand and the minute hand?", ["0°", "7.5°", "15°", "22.5°"], "7.5°"),
    Q("q214", 5, "If 2x + 3y = 19 and x − y = 2, what is x + y?", ["5", "7", "8", "9"], "8"),
    Q("q215", 5, "A sum of money doubles under compound interest in 6 years. At the same rate, in how many years will it become eight times the original?", ["12 years", "15 years", "18 years", "24 years"], "18 years"),
    # Logical & deductive
    Q("q216", 5, "All blloops are razzies. All razzies are lazzies. Which statement MUST be true?", ["All lazzies are blloops", "All blloops are lazzies", "Some razzies are not lazzies", "No lazzies are blloops"], "All blloops are lazzies"),
    Q("q217", 4, "If it rains, the ground gets wet. The ground is NOT wet. What can we logically conclude?", ["It rained lightly", "It did not rain", "The sprinklers were on", "It might have rained"], "It did not rain"),
    Q("q218", 5, "Five people sit in a row. A is left of B, C is right of B, D is left of A, and E is between B and C. Who sits in the exact middle?", ["A", "B", "E", "C"], "B"),
    Q("q219", 5, "Pointing to a photograph, a man says, \"I have no brother or sister, but that man's father is my father's son.\" Whose photograph is it?", ["His own", "His father's", "His son's", "His nephew's"], "His son's"),
    Q("q220", 5, "In a certain code South-East becomes North and North-East becomes West. Following the same rule, what does West become?", ["North-East", "South-East", "North-West", "South-West"], "South-East"),
    Q("q221", 5, "Statement: Some doctors are teachers. All teachers are researchers.  I: Some researchers are doctors.  II: All researchers are teachers.", ["Only I follows", "Only II follows", "Both I and II follow", "Neither follows"], "Only I follows"),
    Q("q222", 4, "Which day of the week is 3 days after the day that comes 2 days before Friday?", ["Friday", "Saturday", "Sunday", "Monday"], "Saturday"),
    Q("q223", 5, "Six people P, Q, R, S, T, U finish a race. P finishes before Q but after R. S finishes after Q but before T. U finishes before R. Who finishes third?", ["P", "Q", "R", "Cannot be determined"], "P"),
    Q("q224", 5, "Three switches outside a closed room control three bulbs inside. You may enter the room only once. How do you match every switch to its bulb?", ["Turn all three on at once", "Turn one on for 10 minutes, turn it off, turn a second on, then enter", "Turn two on and leave one off", "It is impossible with one entry"], "Turn one on for 10 minutes, turn it off, turn a second on, then enter"),
    Q("q225", 5, "Each letter is replaced by the letter three places ahead in the alphabet, then the word is written backwards. How is LOGIC encoded?", ["FLJRO", "FLJOR", "ORJLF", "FKLRO"], "FLJRO"),
    Q("q226", 5, "No heroes are cowards, and some soldiers are cowards. Which statement must be true?", ["No soldiers are heroes", "Some soldiers are not heroes", "All heroes are soldiers", "Some heroes are cowards"], "Some soldiers are not heroes"),
    Q("q227", 5, "Four cards show A, K, 4 and 7. Rule: \"If a card has a vowel on one side, it has an even number on the other.\" Which two cards MUST you flip to test the rule?", ["A and 4", "A and 7", "K and 4", "K and 7"], "A and 7"),
    Q("q228", 5, "Town A is north of Town B. Town C is east of Town B. Town D is south of Town C. Where is Town D relative to Town A?", ["North-East", "South-East", "South-West", "North-West"], "South-East"),
    Q("q229", 5, "Two fathers and two sons go fishing. Each catches one fish, yet only three fish are caught. How is this possible?", ["One fish was thrown back", "They are a grandfather, a father and a son", "Two people shared a fish", "One person did not fish"], "They are a grandfather, a father and a son"),
    Q("q230", 5, "A committee of 5 is chosen from 4 engineers and 5 analysts, with at least 2 engineers and at least 2 analysts. How many committees are possible?", ["80", "90", "100", "110"], "100"),
    # Verbal & sequences (picture items rewritten in words)
    Q("q231", 5, "Shapes appear in this order: filled triangle, empty square, filled pentagon, empty hexagon, filled heptagon. What comes next?", ["Filled octagon", "Empty octagon", "Empty heptagon", "Filled hexagon"], "Empty octagon"),
    Q("q232", 5, "An arrow points North, then North-East, East, South-East and South, turning the same way and by the same amount each time. Which way does it point next?", ["North-West", "South-West", "West", "East"], "South-West"),
    Q("q233", 5, "ARCHITECT is to BLUEPRINT as COMPOSER is to:", ["Symphony", "Score", "Baton", "Orchestra"], "Score"),
    Q("q234", 5, "A dot moves clockwise one corner per frame round a square, starting top-left, and a centre marker appears on frames 1, 3, 5 only. Frame 1: dot top-left with marker. Frame 2: dot top-right. Frame 3: dot bottom-right with marker. Frame 4: dot bottom-left. What is frame 5?", ["Dot top-left, with marker", "Dot top-left, no marker", "Dot top-right, with marker", "Dot bottom-left, with marker"], "Dot top-left, with marker"),
    Q("q235", 4, "Rearrange the letters CIFAIPC to make a real word. What kind of thing is it?", ["A country", "An ocean", "An animal", "A fruit"], "An ocean"),
    Q("q236", 5, "A polygon gains one side each frame and its marked corner turns 15° clockwise each frame. Frame 1: triangle at 0°, then square at 15°, pentagon at 30°, hexagon at 45°, heptagon at 60°. What is frame 6?", ["Octagon with the mark at 75°", "Octagon with the mark at 60°", "Heptagon with the mark at 75°", "Nonagon with the mark at 75°"], "Octagon with the mark at 75°"),
    Q("q237", 4, "Which is the odd one out?", ["Hexagon", "Pentagon", "Cube", "Octagon"], "Cube"),
    Q("q238", 5, "A filled tile sits in one corner of a 2×2 grid and moves clockwise one corner per frame: top-left, top-right, bottom-right, bottom-left. Where is it in frame 5?", ["Top-left", "Top-right", "Bottom-right", "Bottom-left"], "Top-left"),
    Q("q239", 4, "THERMOMETER is to TEMPERATURE as BAROMETER is to:", ["Humidity", "Wind speed", "Atmospheric pressure", "Altitude"], "Atmospheric pressure"),
    Q("q240", 4, "Book is to Chapter as Play is to:", ["Stage", "Act", "Script", "Theatre"], "Act"),
    # Spatial & pattern
    Q("q241", 5, "What letter comes next?  O, T, T, F, F, S, S, ?", ["N", "E", "T", "O"], "E"),
    Q("q242", 5, "What letter comes next?  J, F, M, A, M, J, ?", ["A", "S", "J", "O"], "J"),
    Q("q243", 5, "A 3×3×3 cube is painted red on all six faces and cut into 27 small cubes. How many small cubes have paint on EXACTLY two faces?", ["6", "8", "12", "24"], "12"),
    Q("q244", 4, "The same painted 3×3×3 cube is cut into 27 small cubes. How many have NO paint on any face?", ["0", "1", "3", "6"], "1"),
    Q("q245", 5, "Each position follows its own rule:  AZ, CX, FU, JQ, ?", ["OL", "OK", "PL", "PM"], "OL"),
    Q("q246", 5, "Seven boxes A, B, C, D, E, F and G are stacked vertically, one above another. (1) A is somewhere above B. (2) C is exactly two positions below A. (3) F is immediately below A. (4) D is exactly two positions above F. (5) E is exactly two positions below B. Which box occupies the fourth position from the top?", ["B", "C", "D", "F", "E"], "C"),
    Q("q247", 5, "Complete the sequence (alphabet positions):  C, F, L, X, ?", ["V", "W", "X", "Y"], "V"),
    Q("q248", 5, "How many triangles can be found in a regular pentagram (a five-pointed star drawn with 5 straight lines)?", ["5", "8", "10", "12"], "10"),
    Q("q249", 5, "A cross-shaped net of 6 squares is folded into a cube. How many edges of the flat net are glued to other edges to form the cube?", ["10 edges (5 pairs)", "12 edges (6 pairs)", "14 edges (7 pairs)", "16 edges (8 pairs)"], "14 edges (7 pairs)"),
    Q("q250", 5, "In a certain code EARTH is written FCUXM. How is MOON written in that code?", ["NQRR", "NQRS", "NPRR", "OQRS"], "NQRR"),
    # ---- 25 extra questions at the same level ----
    Q("q251", 5, "Which number comes next?  1, 4, 10, 20, 35, ?", ["52", "54", "56", "58"], "56"),
    Q("q252", 5, "Which number comes next?  2, 3, 5, 9, 17, 33, ?", ["49", "57", "63", "65"], "65"),
    Q("q253", 5, "Which number comes next?  5, 6, 8, 12, 20, 36, ?", ["52", "64", "68", "72"], "68"),
    Q("q254", 5, "Which number comes next?  1, 2, 4, 7, 12, 20, ?", ["30", "31", "32", "33"], "33"),
    Q("q255", 5, "Which number comes next?  3, 8, 18, 38, 78, ?", ["118", "148", "156", "158"], "158"),
    Q("q256", 5, "Each term is the sum of the three before it.  0, 1, 1, 2, 4, 7, 13, 24, ?", ["37", "42", "44", "48"], "44"),
    Q("q257", 5, "A train 150 m long passes a pole in 10 seconds and a platform in 25 seconds. How long is the platform?", ["175 m", "225 m", "250 m", "375 m"], "225 m"),
    Q("q258", 5, "Two numbers add up to 20 and multiply to 96. What is the difference between them?", ["2", "4", "6", "8"], "4"),
    Q("q259", 5, "A can finish a job in 12 days and B in 18 days. They work together for 4 days, then A leaves. How many more days does B need to finish?", ["6", "7", "8", "9"], "8"),
    Q("q260", 5, "The average of 5 numbers is 24. When one number is removed, the average of the remaining four is 22. What number was removed?", ["28", "30", "32", "34"], "32"),
    Q("q261", 5, "Two fair dice are rolled. What is the probability that the sum is 8?", ["1/9", "1/6", "5/36", "7/36"], "5/36"),
    Q("q262", 5, "In how many different ways can the letters of the word LEVEL be arranged?", ["20", "24", "30", "60"], "30"),
    Q("q263", 5, "What is the last digit of 7²⁰²⁶?", ["1", "3", "7", "9"], "9"),
    Q("q264", 5, "How many zeros are at the end of 25! (25 factorial)?", ["4", "5", "6", "7"], "6"),
    Q("q265", 5, "A 4×4×4 cube is painted on all faces and cut into 64 unit cubes. How many unit cubes have paint on exactly ONE face?", ["8", "16", "24", "32"], "24"),
    Q("q266", 5, "On an island, each person always tells the truth or always lies. A says, \"We are both liars.\" What are A and B?", ["A is a liar, B tells the truth", "A tells the truth, B is a liar", "Both are liars", "Both tell the truth"], "A is a liar, B tells the truth"),
    Q("q267", 5, "Anil is taller than Binu, Binu is taller than Chitra, Dev is shorter than Chitra but taller than Esha. Who is the second shortest?", ["Chitra", "Dev", "Esha", "Binu"], "Dev"),
    Q("q268", 5, "If the day before yesterday was Thursday, what day will it be the day after tomorrow?", ["Saturday", "Sunday", "Monday", "Tuesday"], "Monday"),
    Q("q269", 5, "A is B's sister. C is B's mother. D is C's father. How is A related to D?", ["Granddaughter", "Daughter", "Niece", "Great-granddaughter"], "Granddaughter"),
    Q("q270", 5, "Statement: Some pens are books. No book is a pencil.  I: Some pens are not pencils.  II: No pen is a pencil.", ["Only I follows", "Only II follows", "Both follow", "Neither follows"], "Only I follows"),
    Q("q271", 5, "Three boxes are labelled Apples, Oranges and Mixed, and every label is wrong. You may take one fruit out of one box. Which box should you pick from to fix all the labels?", ["The box labelled Apples", "The box labelled Oranges", "The box labelled Mixed", "Any box works equally well"], "The box labelled Mixed"),
    Q("q272", 5, "In a queue of 40 people, Ravi is 12th from the left and Sam is 15th from the right. How many people stand between them?", ["12", "13", "14", "15"], "13"),
    Q("q273", 5, "What letter comes next?  B, D, G, K, P, ?", ["T", "U", "V", "W"], "V"),
    Q("q274", 5, "VIGILANT is to CARELESS as FRUGAL is to:", ["Thrifty", "Extravagant", "Careful", "Stingy"], "Extravagant"),
    Q("q275", 5, "If CAT = 24 and DOG = 26 (each letter is its alphabet position, A = 1), what is BIRD?", ["31", "33", "35", "37"], "33"),
    # ---- batch 3: 25 more very hard questions ----
    Q("q276", 5, "Which number comes next?  2, 5, 10, 17, 26, 37, ?", ["48", "49", "50", "52"], "50"),
    Q("q277", 5, "Which number comes next?  1, 3, 6, 11, 18, 29, ?", ["40", "42", "44", "47"], "42"),
    Q("q278", 5, "Which number comes next?  4, 6, 9, 14, 23, 40, ?", ["63", "67", "73", "77"], "73"),
    Q("q279", 5, "Which number comes next?  7, 9, 13, 21, 37, ?", ["53", "61", "65", "69"], "69"),
    Q("q280", 5, "Which number comes next?  2, 10, 30, 68, 130, ?", ["200", "212", "222", "240"], "222"),
    Q("q281", 5, "Which number comes next?  5, 11, 23, 47, 95, ?", ["143", "181", "190", "191"], "191"),
    Q("q282", 5, "Two patterns are woven together.  2, 3, 4, 6, 8, 12, 16, ?", ["20", "22", "24", "32"], "24"),
    Q("q283", 5, "A two-digit number has digits that add up to 11. When the digits are reversed the number increases by 27. What is the number?", ["38", "47", "56", "29"], "47"),
    Q("q284", 5, "A 40-litre mixture is 25% alcohol. How many litres of water must be added to make it 20% alcohol?", ["5", "8", "10", "12"], "10"),
    Q("q285", 5, "A car drives from A to B at 60 km/h and returns along the same road at 40 km/h. What is its average speed for the whole trip?", ["45 km/h", "48 km/h", "50 km/h", "52 km/h"], "48 km/h"),
    Q("q286", 5, "A price is raised by 20% and then the new price is reduced by 20%. Compared with the original price, the final price is:", ["The same", "4% lower", "4% higher", "2% lower"], "4% lower"),
    Q("q287", 5, "A father is four times as old as his son. In 20 years he will be twice as old as his son. How old is the father now?", ["32", "36", "40", "44"], "40"),
    Q("q288", 5, "A bag holds 4 red and 6 blue balls. Two are drawn without replacement. What is the probability that both are red?", ["4/25", "2/15", "1/6", "2/9"], "2/15"),
    Q("q289", 5, "In how many different ways can 5 people be seated around a round table (rotations count as the same arrangement)?", ["24", "60", "120", "125"], "24"),
    Q("q290", 5, "What is the remainder when 2⁵⁰ is divided by 7?", ["1", "2", "4", "6"], "4"),
    Q("q291", 5, "A says \"B is lying.\" B says \"C is lying.\" C says \"A and B are both lying.\" Exactly who is telling the truth?", ["Only A", "Only B", "Only C", "All three"], "Only B"),
    Q("q292", 5, "In a class of 30, Meera ranks 8th from the top and Nina is 5 places below her. What is Nina's rank from the bottom?", ["16", "17", "18", "19"], "18"),
    Q("q293", 5, "Asha walks 7 km north, then 12 km east, then 2 km south. How far is she from where she started?", ["13 km", "14 km", "17 km", "21 km"], "13 km"),
    Q("q294", 5, "In a mirror, a clock appears to show 4:20. What is the actual time?", ["7:40", "8:40", "7:20", "8:20"], "7:40"),
    Q("q295", 5, "All poets are dreamers. Some dreamers are artists.  I: Some poets are artists.  II: Some artists are dreamers.", ["Only I follows", "Only II follows", "Both follow", "Neither follows"], "Only II follows"),
    Q("q296", 5, "PESSIMIST is to OPTIMIST as SKEPTIC is to:", ["Cynic", "Believer", "Doubter", "Critic"], "Believer"),
    Q("q297", 5, "Which number is the odd one out?  27, 64, 125, 144, 216", ["27", "64", "144", "216"], "144"),
    Q("q298", 5, "What comes next?  ACF, BDG, CEH, ?", ["DFI", "DEI", "DFJ", "EFI"], "DFI"),
    Q("q299", 5, "If the 5th of a month is a Tuesday, what day of the week is the 29th of the same month?", ["Wednesday", "Thursday", "Friday", "Saturday"], "Friday"),
    Q("q300", 5, "A cube has one corner sliced off by a single flat cut through the three neighbouring vertices. How many faces does the remaining solid have?", ["6", "7", "8", "9"], "7"),
    # ---- batch 2: 22 more very hard questions ----
    Q("q301", 5, "Which number comes next?  1, 5, 14, 30, 55, ?", ["81", "86", "91", "96"], "91"),
    Q("q302", 5, "Which number comes next?  6, 11, 21, 41, 81, ?", ["121", "151", "161", "162"], "161"),
    Q("q303", 5, "Which number comes next?  4, 6, 12, 30, 90, ?", ["180", "270", "315", "360"], "315"),
    Q("q304", 5, "Which number comes next?  0, 3, 8, 15, 24, 35, ?", ["46", "47", "48", "50"], "48"),
    Q("q305", 5, "How many three-digit numbers are divisible by 7?", ["126", "127", "128", "129"], "128"),
    Q("q306", 5, "A 40-litre mixture has milk and water in the ratio 3:1. How much water must be added to make the ratio 1:1?", ["10 litres", "15 litres", "20 litres", "30 litres"], "20 litres"),
    Q("q307", 5, "A shopkeeper marks goods up 40% above cost, then gives a 25% discount on the marked price. What is his profit percentage?", ["5%", "10%", "15%", "20%"], "5%"),
    Q("q308", 5, "A father is 3 times as old as his son. In 12 years he will be twice as old as his son. How old is the son now?", ["10", "12", "14", "16"], "12"),
    Q("q309", 5, "What is the sum of all whole numbers from 1 to 100 that are divisible by 3 or by 5?", ["2318", "2418", "2518", "2618"], "2418"),
    Q("q310", 5, "What is the smaller angle between the hands of a clock at 7:20?", ["90°", "100°", "110°", "120°"], "100°"),
    Q("q311", 5, "Pointing to a girl, Ravi says, \"Her mother is the only daughter of my mother.\" How is the girl related to Ravi?", ["Daughter", "Sister", "Niece", "Cousin"], "Niece"),
    Q("q312", 5, "Statement: All cats are animals. Some animals are wild.  I: Some cats are wild.  II: Some wild things are animals.", ["Only I follows", "Only II follows", "Both follow", "Neither follows"], "Only II follows"),
    Q("q313", 5, "Priya is 7th from the top and 28th from the bottom in a class. How many students are in the class?", ["33", "34", "35", "36"], "34"),
    Q("q314", 5, "In a non-leap year, 5 March is a Monday. What day is 1 April of the same year?", ["Friday", "Saturday", "Sunday", "Monday"], "Sunday"),
    Q("q315", 5, "3 is to 28 as 4 is to ?  (the same rule applies)", ["48", "63", "65", "80"], "65"),
    Q("q316", 5, "PROLOGUE is to EPILOGUE as OVERTURE is to:", ["Finale", "Opera", "Aria", "Conductor"], "Finale"),
    Q("q317", 5, "A 5×5×5 cube is painted on all faces and cut into 125 unit cubes. How many unit cubes have no paint at all?", ["9", "27", "36", "64"], "27"),
    Q("q318", 5, "How many squares of all sizes are in a 4×4 grid of small squares?", ["16", "20", "30", "36"], "30"),
    Q("q319", 5, "What letter comes next?  Z, X, U, Q, L, ?", ["E", "F", "G", "H"], "F"),
    Q("q320", 5, "In a code, TIGER is written UKJIW. How is WOLF written?", ["XQOJ", "XPOJ", "XQNJ", "YQOJ"], "XQOJ"),
    Q("q321", 5, "A price is raised by 25% and then reduced by 20%. What is the net change from the original price?", ["No change", "5% increase", "5% decrease", "10% increase"], "No change"),
    Q("q322", 5, "If a + b = 10 and ab = 21, what is a² + b²?", ["56", "58", "60", "62"], "58"),
    # ---- batch 4: 100 more very hard questions ----
    Q("q323", 5, "A father is 4 times as old as his son. In 12 years he will be only twice as old as his son. How old is the son now?", ["4", "16", "6", "5"], "6"),
    Q("q324", 5, "A and B together can do a job in 12 days. A alone can do it in 14 days. How many days would B alone take?", ["101", "80", "76", "84"], "84"),
    Q("q325", 5, "What is the value of 1³ + 2³ + 3³ + … + 9³?", ["2024", "2028", "2025", "45"], "2025"),
    Q("q326", 5, "A man walks 16 km south, then 15 km east, and then 8 km north. How far is he from his starting point?", ["39 km", "16 km", "23 km", "17 km"], "17 km"),
    Q("q327", 5, "What is the smaller angle between the hour hand and the minute hand of a clock at 4:05?", ["92.5°", "85°", "267.5°", "97.5°"], "92.5°"),
    Q("q328", 5, "In a certain code, TABLE is written as YEENF. How is CHAIR written in that code?", ["EGCHT", "DJDMW", "HLDKS", "DIBJS"], "HLDKS"),
    Q("q329", 5, "Find the missing number:  3, 16, 45, ?, 175, 288", ["98", "115", "96", "125"], "96"),
    Q("q330", 5, "What is the remainder when 5^97 is divided by 7?", ["6", "5", "2", "0"], "5"),
    Q("q331", 5, "In a certain code, LION is written as MKRR. How is STONE written in that code?", ["USQMG", "TUPOF", "TVRRJ", "XXRPF"], "TVRRJ"),
    Q("q332", 5, "Which number comes next?  9, 24, 51, 96, 165, ?", ["264", "268", "254", "265"], "264"),
    Q("q333", 5, "Each letter moves forward in the alphabet by a growing step. What letter comes next?  A, B, E, J, Q, ?", ["Z", "Y", "R", "X"], "Z"),
    Q("q334", 5, "Which number comes next?  7, 20, 45, 88, 155, ?", ["254", "260", "252", "249"], "252"),
    Q("q335", 5, "How many 3-digit numbers with all different digits are divisible by 5?", ["163", "136", "144", "146"], "136"),
    Q("q336", 5, "Each of three friends A, B and C always tells the truth or always lies. A says: \"B and C are both lying.\" B says: \"A is telling the truth.\" C says: \"B is lying.\" Who is lying?", ["Only B", "Only A", "Only C", "A and B"], "A and B"),
    Q("q337", 5, "A and B together can do a job in 12 days. A alone can do it in 16 days. How many days would B alone take?", ["40", "53", "54", "48"], "48"),
    Q("q338", 5, "The average of 12 numbers is 32. When one more number is added, the average becomes 40. What is the number added?", ["134", "135", "141", "136"], "136"),
    Q("q339", 5, "A bus goes from town P to town Q at 30 km/h and comes back by the same road at 90 km/h. What is its average speed for the whole round trip?", ["50 km/h", "42 km/h", "45 km/h", "47 km/h"], "45 km/h"),
    Q("q340", 5, "Three bells ring every 9, 15 and 24 minutes. They ring together at 9:00 AM. After how many minutes will they next ring together?", ["72 minutes", "120 minutes", "720 minutes", "360 minutes"], "360 minutes"),
    Q("q341", 5, "In the year 2027, which is not a leap year, 3 February falls on a Wednesday. On which day of the week does 22 June fall?", ["Friday", "Monday", "Tuesday", "Saturday"], "Tuesday"),
    Q("q342", 5, "What is the smaller angle between the hour hand and the minute hand of a clock at 4:50?", ["160°", "180°", "155°", "170°"], "155°"),
    Q("q343", 5, "A pipe fills an empty tank in 20 hours and a second pipe empties the full tank in 28 hours. If both pipes are opened together on the empty tank, how long does it take to fill?", ["66 hours", "8 hours", "48 hours", "70 hours"], "70 hours"),
    Q("q344", 5, "Which number comes next?  4, 13, 41, 126, 382, ?", ["1156", "1146", "1151", "1147"], "1151"),
    Q("q345", 5, "In how many different ways can the letters of the word TOMATO be arranged?", ["216", "184", "180", "174"], "180"),
    Q("q346", 5, "A cyclist rides at 40 km/h. A motorcyclist starts 3 hours later from the same place at 70 km/h on the same road. How many hours after the motorcyclist starts does he catch the cyclist?", ["4 hours", "8 hours", "5 hours", "3 hours"], "4 hours"),
    Q("q347", 5, "Which number comes next?  6, 8, 14, 26, 46, ?", ["72", "79", "74", "76"], "76"),
    Q("q348", 5, "The average of 6 numbers is 28. When one more number is added, the average becomes 31. What is the number added?", ["49", "46", "31", "39"], "49"),
    Q("q349", 5, "Each term depends on the three before it. Which number comes next?  3, 2, 1, 6, 9, 16, 31, ?", ["62", "54", "56", "66"], "56"),
    Q("q350", 5, "The present ages of two brothers are in the ratio 4:7. After 10 years, their ages will be in the ratio 13:19. What is the present age of the elder brother?", ["28", "26", "34", "29"], "28"),
    Q("q351", 5, "Which number comes next?  1, 2, 5, 16, 65, ?", ["323", "326", "325", "321"], "326"),
    Q("q352", 5, "How many zeros are at the end of 178! (178 factorial)?", ["34", "39", "43", "40"], "43"),
    Q("q353", 5, "In how many ways can 7 identical sweets be shared among 3 children so that every child gets at least 1?", ["14", "15", "21", "7"], "15"),
    Q("q354", 5, "Six books A, B, C, D, E and F are placed in a single pile, one on top of another. Position 1 is the top. (1) B is exactly two positions above D. (2) A is somewhere above E. (3) C is at the top. (4) B is neither at the top nor at the bottom. (5) B is somewhere above F. (6) D is exactly two positions above F. Which one is in position 5 from the top?", ["F", "E", "D", "C"], "E"),
    Q("q355", 5, "What is the smallest positive integer that leaves remainder 6 when divided by 7, remainder 4 when divided by 8, and remainder 5 when divided by 9?", ["363", "356", "347", "860"], "356"),
    Q("q356", 5, "There are 11 points in a plane, and exactly 5 of them lie on one straight line. No other three are in a line. How many triangles can be formed with these points as corners?", ["157", "145", "155", "165"], "155"),
    Q("q357", 5, "How many squares of all sizes can be found in an 8×8 grid of small squares?", ["204", "214", "200", "64"], "204"),
    Q("q358", 5, "What is the value of 1² + 2² + 3² + … + 23²?", ["4320", "4316", "4324", "6348"], "4324"),
    Q("q359", 5, "How many binary strings of length 12 (made only of 0 and 1) have no two 1s next to each other?", ["375", "381", "377", "1024"], "377"),
    Q("q360", 5, "What is the last digit of 17^455 + 4^1042?", ["2", "1", "3", "9"], "9"),
    Q("q361", 5, "A bag holds 3 red, 2 blue balls. 3 balls are drawn one after another without replacement. What is the probability that all 3 are the same colour?", ["1/5", "7/25", "1/13", "1/10"], "1/10"),
    Q("q362", 5, "A 96-litre mixture contains milk and water in the ratio 5:3. How much water must be added to make the ratio of milk to water 5:5 (equal amounts)?", ["22 litres", "26 litres", "24 litres", "29 litres"], "24 litres"),
    Q("q363", 5, "Find the missing number:  4, 20, 54, ?, 200, 324", ["112", "113", "107", "109"], "112"),
    Q("q364", 5, "A 5×5×5 cube is painted on all six faces and then cut into 125 unit cubes. How many unit cubes have exactly two faces painted?", ["33", "60", "36", "37"], "36"),
    Q("q365", 5, "A shopkeeper marks his goods 20% above the cost price and then gives a discount of 30% on the marked price. What is his overall result?", ["16% profit", "10% loss", "16% loss", "18.5% loss"], "16% loss"),
    Q("q366", 5, "How many triangles can be formed from the vertices of a regular 12-sided polygon if no side of the triangle may be a side of the polygon?", ["104", "108", "114", "112"], "112"),
    Q("q367", 5, "At compound interest, a sum becomes 2 times itself in 6 years. In how many years will it become 4 times itself?", ["24 years", "18 years", "16 years", "12 years"], "12 years"),
    Q("q368", 5, "Which number comes next?  8, 30, 72, 140, 240, ?", ["454", "383", "372", "378"], "378"),
    Q("q369", 5, "A robot moves only right or up along grid lines from the bottom-left corner (0,0) to the top-right corner (4,6). It must avoid the point (2,1). How many different routes are there?", ["151", "152", "147", "132"], "147"),
    Q("q370", 5, "Which number comes next?  1, 4, 14, 45, 139, ?", ["380", "432", "422", "338"], "422"),
    Q("q371", 5, "Two fair dice are rolled. What is the probability that the sum of the numbers shown is at least 6?", ["13/18", "25/36", "7/9", "3/4"], "13/18"),
    Q("q372", 5, "A 4×4×4 cube is painted on all six faces and then cut into 64 unit cubes. How many unit cubes have exactly two faces painted?", ["26", "24", "16", "14"], "24"),
    Q("q373", 5, "Three bells ring every 6, 14 and 22 minutes. They ring together at 9:00 AM. After how many minutes will they next ring together?", ["154 minutes", "42 minutes", "66 minutes", "462 minutes"], "462 minutes"),
    Q("q374", 5, "How many 3-digit numbers have digits that add up to 12?", ["62", "71", "66", "58"], "66"),
    Q("q375", 5, "A bag holds 6 red, 2 blue balls. 2 balls are drawn one after another without replacement. What is the probability that both are the same colour?", ["15/28", "5/8", "16/31", "4/7"], "4/7"),
    Q("q376", 5, "Each letter moves forward in the alphabet by a growing step. What letter comes next?  D, F, I, M, R, ?", ["X", "W", "Y", "S"], "X"),
    Q("q377", 5, "What is the remainder when 8^244 is divided by 13?", ["2", "4", "1", "11"], "1"),
    Q("q378", 5, "A price is raised by 10% and then reduced by 45%. What is the net change from the original price?", ["39.5% decrease", "17.5% decrease", "35% decrease", "39.5% increase"], "39.5% decrease"),
    Q("q379", 5, "A train 210 m long crosses a signal pole in 21 seconds and a platform in 46 seconds. What is the length of the platform?", ["355 m", "250 m", "460 m", "200 m"], "250 m"),
    Q("q380", 5, "Six files A, B, C, D, E and F are stacked in a tray, one above another. Position 1 is the top. (1) A is somewhere above D. (2) B is neither at the top nor at the bottom. (3) E is somewhere above B. (4) C is immediately above D. (5) A is exactly two positions above E. (6) F is neither at the top nor at the bottom. Which one is in position 2 from the top?", ["E", "F", "B", "D"], "F"),
    Q("q381", 5, "Six books A, B, C, D, E and F are placed in a single pile, one on top of another. Position 1 is the top. (1) F is at the top. (2) A is at the bottom. (3) D is somewhere above B. (4) D is somewhere above A. (5) F is exactly two positions above B. (6) C is immediately above E. Which one is in position 4 from the top?", ["F", "C", "D", "E"], "C"),
    Q("q382", 5, "In a certain code, HORSE is written as JSXAO. How is RIVER written in that code?", ["TMBMB", "WMYGS", "SKYIW", "SJWFS"], "TMBMB"),
    Q("q383", 5, "What is the smallest positive integer that leaves remainder 1 when divided by 4, remainder 4 when divided by 5, and remainder 4 when divided by 7?", ["109", "110", "249", "102"], "109"),
    Q("q384", 5, "In how many different ways can the letters of the word PEPPER be arranged?", ["54", "60", "65", "62"], "60"),
    Q("q385", 5, "A shopkeeper marks his goods 40% above the cost price and then gives a discount of 10% on the marked price. What is his overall result?", ["29% profit", "26% profit", "23.5% profit", "26% loss"], "26% profit"),
    Q("q386", 5, "Two cars start at the same time from places 900 km apart and drive towards each other at 44 km/h and 46 km/h. After how long do they meet?", ["9.5 hours", "10.5 hours", "10 hours", "11 hours"], "10 hours"),
    Q("q387", 5, "Each of three friends A, B and C always tells the truth or always lies. A says: \"B is lying.\" B says: \"A and C are both truthful or both lying.\" C says: \"B is telling the truth.\" Who is lying?", ["B and C", "Only C", "A and B", "Only A"], "B and C"),
    Q("q388", 5, "Which number comes next?  3, 8, 24, 48, 120, ?", ["168", "165", "171", "134"], "168"),
    Q("q389", 5, "How many positive divisors does 420 have?", ["29", "14", "24", "20"], "24"),
    Q("q390", 5, "A train 240 m long crosses a signal pole in 16 seconds and a platform in 41 seconds. What is the length of the platform?", ["495 m", "615 m", "375 m", "325 m"], "375 m"),
    Q("q391", 5, "Which number comes next?  3, 4, 9, 28, 113, ?", ["566", "568", "564", "560"], "566"),
    Q("q392", 5, "Which number comes next?  6, 9, 18, 45, 126, ?", ["295", "369", "370", "371"], "369"),
    Q("q393", 5, "What is the last digit of 9^243 + 4^229?", ["4", "6", "5", "3"], "3"),
    Q("q394", 5, "How many zeros are at the end of 263! (263 factorial)?", ["64", "61", "63", "68"], "64"),
    Q("q395", 5, "How many positive divisors does 900 have?", ["25", "24", "35", "27"], "27"),
    Q("q396", 5, "In the year 2027, which is not a leap year, 19 May falls on a Wednesday. On which day of the week does 16 March fall?", ["Sunday", "Monday", "Tuesday", "Saturday"], "Tuesday"),
    Q("q397", 5, "A 36-litre mixture contains milk and water in the ratio 3:1. How much water must be added to make the ratio of milk to water 3:3 (equal amounts)?", ["18 litres", "20 litres", "36 litres", "16 litres"], "18 litres"),
    Q("q398", 5, "Which number comes next?  3, 4, 12, 39, 103, ?", ["238", "228", "224", "274"], "228"),
    Q("q399", 5, "Six files A, B, C, D, E and F are stacked in a tray, one above another. Position 1 is the top. (1) F is exactly two positions above C. (2) D is exactly two positions above A. (3) B is immediately above F. (4) A is neither at the top nor at the bottom. (5) F is somewhere above E. (6) D is immediately above C. Which one is in position 2 from the top?", ["A", "F", "E", "C"], "F"),
    Q("q400", 5, "How many rectangles of all sizes (squares included) are in a grid made of 5 by 6 small squares?", ["314", "319", "325", "315"], "315"),
    Q("q401", 5, "A committee of 5 is to be chosen from 6 men and 4 women so that it has at least 3 men and at least 1 woman. In how many ways can this be done?", ["80", "188", "176", "180"], "180"),
    Q("q402", 5, "Six boxes A, B, C, D, E and F are stacked vertically, one above another. Position 1 is the top. (1) A is neither at the top nor at the bottom. (2) B is at the bottom. (3) C is neither at the top nor at the bottom. (4) C is immediately above A. (5) F is exactly two positions above E. (6) D is somewhere above E. Which one is in position 2 from the top?", ["A", "D", "B", "F"], "D"),
    Q("q403", 5, "In a row of boys, Arun is 16th from the left end and Bala is 17th from the right end. There are exactly 12 boys between them. How many boys are in the row?", ["51", "45", "43", "50"], "45"),
    Q("q404", 5, "At compound interest, a sum becomes 3 times itself in 5 years. In how many years will it become 9 times itself?", ["40 years", "10 years", "15 years", "13 years"], "10 years"),
    Q("q405", 5, "Each term is built from the two before it. Which number comes next?  4, 2, 7, 10, 18, 29, ?", ["58", "40", "48", "44"], "48"),
    Q("q406", 5, "A committee of 4 is to be chosen from 5 men and 5 women so that it has at least 1 man and at least 1 woman. In how many ways can this be done?", ["190", "200", "240", "196"], "200"),
    Q("q407", 5, "Two fair dice are rolled. What is the probability that the sum of the numbers shown is at least 5?", ["29/36", "8/9", "31/36", "5/6"], "5/6"),
    Q("q408", 5, "Each term depends on the three before it. Which number comes next?  2, 1, 3, 6, 10, 19, 35, ?", ["65", "62", "64", "60"], "64"),
    Q("q409", 5, "Which number comes next?  4, 6, 10, 18, 34, ?", ["73", "66", "64", "71"], "66"),
    Q("q410", 5, "A bus goes from town P to town Q at 90 km/h and comes back by the same road at 110 km/h. What is its average speed for the whole round trip?", ["104 km/h", "99 km/h", "96 km/h", "100 km/h"], "99 km/h"),
    Q("q411", 5, "A robot moves only right or up along grid lines from the bottom-left corner (0,0) to the top-right corner (7,3). It must avoid the point (1,2). How many different routes are there?", ["99", "105", "21", "98"], "99"),
    Q("q412", 5, "Two patterns are woven together. Which number comes next?  3, 2, 8, 6, 13, 18, 18, 54, ?", ["17", "23", "33", "31"], "23"),
    Q("q413", 5, "Each of three friends A, B and C always tells the truth or always lies. A says: \"B and C are both truthful or both lying.\" B says: \"C is lying.\" C says: \"A is telling the truth.\" Who is lying?", ["Only A", "A and C", "B and C", "Only B"], "A and C"),
    Q("q414", 5, "A pipe fills an empty tank in 6 hours and a second pipe empties the full tank in 10 hours. If both pipes are opened together on the empty tank, how long does it take to fill?", ["16 hours", "11 hours", "15 hours", "18 hours"], "15 hours"),
    Q("q415", 5, "Which number comes next?  10, 36, 84, 160, 270, ?", ["504", "420", "414", "462"], "420"),
    Q("q416", 5, "Six books A, B, C, D, E and F are placed in a single pile, one on top of another. Position 1 is the top. (1) E is at the bottom. (2) D is somewhere above A. (3) A is neither at the top nor at the bottom. (4) B is immediately above F. (5) D is immediately above B. (6) A is somewhere above C. Which one is in position 5 from the top?", ["C", "E", "B", "D"], "C"),
    Q("q417", 5, "Each term is built from the two before it. Which number comes next?  4, 4, 9, 14, 24, 39, ?", ["72", "64", "51", "77"], "64"),
    Q("q418", 5, "Two patterns are woven together. Which number comes next?  2, 4, 5, 8, 8, 16, 11, 32, ?", ["10", "18", "9", "14"], "14"),
    Q("q419", 5, "A man walks 27 km north, then 21 km west, and then 7 km south. How far is he from his starting point?", ["27 km", "55 km", "29 km", "31 km"], "29 km"),
    Q("q420", 5, "In how many different ways can the letters of the word SUCCESS be arranged?", ["420", "504", "422", "412"], "420"),
    Q("q421", 5, "Which number comes next?  5, 10, 26, 50, 122, ?", ["168", "171", "170", "145"], "170"),
    Q("q422", 5, "A price is raised by 30% and then reduced by 50%. What is the net change from the original price?", ["35% decrease", "34% decrease", "35% increase", "20% decrease"], "35% decrease"),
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
