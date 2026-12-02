"""
Question bank with a difficulty level for every question.

level 1 = very easy (young children) … level 5 = hard (adults).

The test picks 12 questions whose level is closest to the target difficulty of
the test-taker's age band (see AGE_BANDS in scoring.py), so a 7-year-old gets
easy questions and an adult gets hard ones.

Each question: id (unique, never reuse), level (1–5), text, options,
answer (index of the correct option, starting at 0).
"""

QUESTION_BANK = [
    # ---------------- Level 1: very easy ----------------
    {"id": "c1", "level": 1, "text": "Which number comes next?  2, 4, 6, 8, ?",
     "options": ["9", "10", "11", "12"], "answer": 1},
    {"id": "c2", "level": 1, "text": "Which one is different from the others?",
     "options": ["Apple", "Banana", "Carrot", "Mango"], "answer": 2},
    {"id": "c3", "level": 1, "text": "You have 5 candies and eat 2. How many are left?",
     "options": ["2", "3", "4", "7"], "answer": 1},
    {"id": "c4", "level": 1, "text": "Cat is to kitten as dog is to ...",
     "options": ["Calf", "Cub", "Puppy", "Foal"], "answer": 2},
    {"id": "c5", "level": 1, "text": "Which shape has exactly 3 sides?",
     "options": ["Square", "Circle", "Triangle", "Rectangle"], "answer": 2},
    {"id": "c8", "level": 1, "text": "Which word means the opposite of \"hot\"?",
     "options": ["Warm", "Cold", "Sunny", "Fire"], "answer": 1},
    {"id": "c9", "level": 1, "text": "Which number comes next?  3, 6, 9, 12, ?",
     "options": ["13", "14", "15", "16"], "answer": 2},
    {"id": "c12", "level": 1, "text": "Which one does NOT belong?",
     "options": ["Circle", "Square", "Triangle", "Red"], "answer": 3},

    # ---------------- Level 2: easy ----------------
    {"id": "c6", "level": 2, "text": "What comes next?  A, C, E, G, ?",
     "options": ["H", "I", "J", "K"], "answer": 1},
    {"id": "c7", "level": 2, "text": "Tom is taller than Sam. Sam is taller than Lily. Who is the shortest?",
     "options": ["Tom", "Sam", "Lily", "Can't tell"], "answer": 2},
    {"id": "c10", "level": 2, "text": "If yesterday was Monday, what day is tomorrow?",
     "options": ["Tuesday", "Wednesday", "Thursday", "Sunday"], "answer": 1},
    {"id": "c11", "level": 2, "text": "How many legs do 3 dogs have altogether?",
     "options": ["9", "10", "12", "16"], "answer": 2},
    {"id": "e1", "level": 2, "text": "Which is heavier: 1 kg of cotton or 1 kg of iron?",
     "options": ["Cotton", "Iron", "They weigh the same", "Can't tell"], "answer": 2},
    {"id": "e2", "level": 2, "text": "How many minutes are there in 2½ hours?",
     "options": ["120", "130", "150", "250"], "answer": 2},
    {"id": "t2", "level": 2, "text": "Book is to reading as fork is to ...",
     "options": ["Kitchen", "Eating", "Spoon", "Cooking"], "answer": 1},
    {"id": "t3", "level": 2, "text": "Which one is the odd one out?",
     "options": ["Mercury", "Venus", "Moon", "Mars"], "answer": 2},
    {"id": "t10", "level": 2, "text": "Ravi faces north, turns right 90°, then turns right 90° again. Which way is he facing?",
     "options": ["East", "West", "South", "North"], "answer": 2},
    {"id": "a8", "level": 2, "text": "Which one is the odd one out?",
     "options": ["Violin", "Cello", "Flute", "Guitar"], "answer": 2},
    {"id": "a12", "level": 2, "text": "Which number comes next?  1, 4, 9, 16, 25, ?",
     "options": ["30", "34", "36", "49"], "answer": 2},

    # ---------------- Level 3: medium ----------------
    {"id": "t1", "level": 3, "text": "Which number comes next?  3, 9, 27, 81, ?",
     "options": ["162", "243", "324", "108"], "answer": 1},
    {"id": "t4", "level": 3, "text": "All bloops are razzies and all razzies are lazzies. Are all bloops definitely lazzies?",
     "options": ["Yes", "No", "Only some", "Can't tell"], "answer": 0},
    {"id": "t6", "level": 3, "text": "Which number comes next?  1, 1, 2, 3, 5, 8, ?",
     "options": ["11", "12", "13", "15"], "answer": 2},
    {"id": "t7", "level": 3, "text": "The letters CIFAPIC can be rearranged to name a(n) ...",
     "options": ["City", "Animal", "Ocean", "Country"], "answer": 2},
    {"id": "t8", "level": 3, "text": "Which number is missing?  2, 6, 12, 20, 30, ?",
     "options": ["36", "40", "42", "44"], "answer": 2},
    {"id": "t11", "level": 3, "text": "Which number does NOT belong?  2, 3, 5, 9, 11",
     "options": ["2", "3", "9", "11"], "answer": 2},
    {"id": "a1", "level": 3, "text": "Which number comes next?  2, 3, 5, 7, 11, 13, ?",
     "options": ["15", "16", "17", "19"], "answer": 2},
    {"id": "a5", "level": 3, "text": "A train travels 300 km in 2.5 hours. What is its average speed?",
     "options": ["100 km/h", "110 km/h", "120 km/h", "150 km/h"], "answer": 2},
    {"id": "a7", "level": 3, "text": "Which word can be made by rearranging the letters of LISTEN?",
     "options": ["STOLEN", "SILENT", "LISTED", "SAINTS"], "answer": 1},
    {"id": "a9", "level": 3, "text": "Mary's father has five daughters: Nana, Nene, Nini, Nono. What is the fifth daughter's name?",
     "options": ["Nunu", "Mary", "Nina", "Not enough information"], "answer": 1},

    # ---------------- Level 4: hard ----------------
    {"id": "t5", "level": 4, "text": "A shirt costs ₹800 after a 20% discount. What was its original price?",
     "options": ["₹960", "₹1000", "₹1200", "₹880"], "answer": 1},
    {"id": "t9", "level": 4, "text": "If 5 machines make 5 widgets in 5 minutes, how long do 100 machines take to make 100 widgets?",
     "options": ["1 minute", "5 minutes", "20 minutes", "100 minutes"], "answer": 1},
    {"id": "a3", "level": 4, "text": "Some doctors are teachers. All teachers are graduates. Which statement must be true?",
     "options": ["All doctors are graduates", "Some doctors are graduates",
                 "All graduates are teachers", "No doctor is a graduate"], "answer": 1},
    {"id": "a4", "level": 4, "text": "\"Ephemeral\" is closest in meaning to ...",
     "options": ["Eternal", "Short-lived", "Mysterious", "Delicate"], "answer": 1},
    {"id": "a10", "level": 4, "text": "Which number comes next?  3, 5, 9, 17, 33, ?",
     "options": ["49", "57", "65", "66"], "answer": 2},
    {"id": "e3", "level": 4, "text": "If APPLE is written as BQQMF in a code, how is MANGO written?",
     "options": ["NBOHP", "NBNHP", "OBOHP", "NCOHP"], "answer": 0},
    {"id": "e4", "level": 4, "text": "Anita is Bimal's sister. Bimal is Chetan's father. What is Anita to Chetan?",
     "options": ["Mother", "Aunt", "Sister", "Grandmother"], "answer": 1},

    # ---------------- Level 5: very hard ----------------
    {"id": "t12", "level": 5, "text": "A clock shows 3:15. What is the angle between the hour and minute hands?",
     "options": ["0°", "7.5°", "15°", "30°"], "answer": 1},
    {"id": "a2", "level": 5, "text": "A bat and a ball cost ₹110 in total. The bat costs ₹100 more than the ball. How much is the ball?",
     "options": ["₹10", "₹5", "₹15", "₹1"], "answer": 1},
    {"id": "a6", "level": 5, "text": "A patch of lilies doubles in size every day and covers the whole lake in 48 days. On which day did it cover half the lake?",
     "options": ["24", "36", "46", "47"], "answer": 3},
    {"id": "a11", "level": 5, "text": "A price rises by 10% and then falls by 10%. What is the overall change?",
     "options": ["No change", "1% increase", "1% decrease", "2% decrease"], "answer": 2},
    {"id": "e5", "level": 5, "text": "Which number comes next?  1, 2, 6, 24, 120, ?",
     "options": ["240", "600", "720", "840"], "answer": 2},
]

QUESTIONS_BY_ID = {q["id"]: q for q in QUESTION_BANK}
QUESTIONS_PER_TEST = 12


def select_questions(target_level, count=QUESTIONS_PER_TEST):
    """
    Pick `count` questions whose difficulty is closest to `target_level`,
    then order them from easiest to hardest.
    """
    ranked = sorted(
        enumerate(QUESTION_BANK),
        key=lambda pair: (abs(pair[1]["level"] - target_level), pair[1]["level"], pair[0]),
    )
    chosen = [q for _, q in ranked[:count]]
    return sorted(chosen, key=lambda q: q["level"])
