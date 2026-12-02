"""
Question bank: 100 questions, each with a difficulty level.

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
]

QUESTIONS_BY_ID = {q["id"]: q for q in QUESTION_BANK}
QUESTIONS_PER_TEST = 12


def select_questions(target_level, count=QUESTIONS_PER_TEST, avoid_ids=(), rng=random):
    """
    Pick `count` random questions that suit `target_level`, ordered easiest -> hardest.

    - Questions whose level is close to the target are far more likely to be chosen.
    - Questions in `avoid_ids` (seen in the user's recent tests) are made ~20x less likely,
      so repeats only happen when there's no fresh question left at that difficulty.
    Weighted random sampling without replacement (Efraimidis-Spirakis).
    """
    avoid = set(avoid_ids)

    def key(q):
        weight = math.exp(-((q["level"] - target_level) ** 2) / (2 * 0.6 ** 2))
        if q["id"] in avoid:
            weight *= 0.05
        weight = max(weight, 1e-12)
        return math.log(1.0 - rng.random()) / weight  # larger (closer to 0) = more likely

    chosen = sorted(QUESTION_BANK, key=key, reverse=True)[:count]
    return sorted(chosen, key=lambda q: (q["level"], rng.random()))
