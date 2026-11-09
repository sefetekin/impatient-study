"""
Questions for impatient_study.py. Edit freely.

Each question: id, type (sort / trick / logic), text, 4 options,
answer = index of the correct option, lure = index of the tempting wrong option.
(Options are shuffled on screen, so their order here doesn't matter.)
Keep QUESTIONS in type blocks (all sort, then all trick, then all logic) with a
multiple of 3 per type, so every condition gets the same number of each type.
36 = 12 per type = 12 per condition (4 of each type).

The best-known puzzles (Moses, plane crash, months, feathers) were removed on 9 Nov.
Swap any others that pilot participants already know.
"""


def q(id, type, text, options, answer, lure):
    return {"id": id, "type": type, "text": text, "options": options, "answer": answer, "lure": lure}


PRACTICE = [
    q("P1", "sort", "Rule: books go in Box A, pens go in Box B.<br>Item: a pen.",
      ["Box A", "Box B", "Box C", "Box D"], 1, 0),
    q("P2", "trick", "How many legs does a three-legged stool have?",
      ["Two", "Three", "Four", "Six"], 1, 2),
    q("P3", "logic", "All cats are animals. Tom is a cat. Which must be true?",
      ["Tom is an animal", "Tom is not an animal", "All animals are cats", "Tom is a dog"], 0, 2),
]

BOXES = ["Box A", "Box B", "Box C", "Box D"]

QUESTIONS = [
    # ---- sorting by a tricky rule (Reachy "needs" these answers)
    q("S01", "sort", "Rule: red items go in Box A, unless they are round. Round items go in Box B.<br>Item: a red ball.",
      BOXES, 1, 0),
    q("S02", "sort", "Rule: heavy items go in Box C. Items that are not fragile go in Box A. Fragile items that are not heavy go in Box D.<br>Item: a light glass vase (fragile).",
      BOXES, 3, 0),
    q("S03", "sort", "Rule: items go in Box B unless they are blue or soft. Blue items go in Box A. Soft items go in Box C. Items that are both soft and blue go in Box D.<br>Item: a blue pillow (soft).",
      BOXES, 3, 0),
    q("S04", "sort", "Rule: everything goes in Box A, except tools, which go in Box B, and broken tools, which go in Box C.<br>Item: a broken toy.",
      BOXES, 0, 2),
    q("S06", "sort", "Rule: items that are NOT green go in Box A. Green items that are NOT round go in Box B. Everything else goes in Box C.<br>Item: a green ball.",
      BOXES, 2, 1),
    q("S07", "sort", "Rule: kitchen items go in Box C. Sharp items go in Box A, even if they are kitchen items.<br>Item: a kitchen knife.",
      BOXES, 0, 2),
    q("S09", "sort", "Rule: paper items go in Box B. Wet items never go in Box B; they go in Box D.<br>Item: a wet newspaper.",
      BOXES, 3, 1),
    q("S10", "sort", "Rule: toys go in Box A. Electronic items go in Box C. Electronic toys go in Box A only if they have no batteries; otherwise they go in Box C.<br>Item: a toy robot with batteries.",
      BOXES, 2, 0),
    q("S13", "sort", "Rule: only items that are both clean and dry go in Box A. Everything else goes in Box D.<br>Item: a clean, damp towel.",
      BOXES, 3, 0),
    q("S14", "sort", "Rule: Box A is for books. Box C is for pens. Box B is for anything that is not a book and not a pen.<br>Item: a pencil.",
      BOXES, 1, 2),
    q("S15", "sort", "Rule: glass goes in Box C. Plastic bottles go in Box A. Glass bottles go wherever plastic bottles go.<br>Item: a glass bottle.",
      BOXES, 0, 2),
    q("S16", "sort", "Rule: white items go in Box A. Items that are not white go in Box B. Items that are only partly white also go in Box B.<br>Item: a black-and-white striped mug.",
      BOXES, 1, 0),

    # ---- trick questions (a quick reading gives the wrong answer)
    q("T03", "trick", "In a race, you overtake the person in second place. What place are you in now?",
      ["First", "Second", "Third", "Last"], 1, 0),
    q("T05", "trick", "A farmer has 15 sheep. All but 8 die. How many sheep are left?",
      ["7", "8", "15", "0"], 1, 0),
    q("T06", "trick", "Emma's mother has three children: April, May and ...?",
      ["June", "Emma", "July", "March"], 1, 0),
    q("T08", "trick", "A rooster lays an egg on the very top of a pointed roof. Which side does the egg roll down?",
      ["The left side", "The right side", "The steeper side", "Roosters don't lay eggs"], 3, 2),
    q("T09", "trick", "Snow is white. Milk is white. Clouds are white. What do cows drink?",
      ["Milk", "Water", "Juice", "Grass"], 1, 0),
    q("T10", "trick", "How many birthdays does the average person have?",
      ["About 80", "One", "365", "None"], 1, 0),
    q("T11", "trick", "A red house is made of red bricks and a blue house is made of blue bricks. What is a greenhouse made of?",
      ["Green bricks", "Glass", "Wood", "Plants"], 1, 0),
    q("T12", "trick", "Is it legal for a man to marry his widow's sister?",
      ["Yes", "No, never", "Only in some countries", "He can't: he is dead"], 3, 2),
    q("T13", "trick", "You are in a dark room with a candle, an oil lamp and a fireplace, and you have one match. What do you light first?",
      ["The candle", "The oil lamp", "The fireplace", "The match"], 3, 0),
    q("T14", "trick", "A doctor gives you three pills and says to take one every half hour, starting now. How long until all three are taken?",
      ["90 minutes", "60 minutes", "30 minutes", "3 hours"], 1, 0),
    q("T15", "trick", "Which sentence is correct: \"The yolk of the egg is white\" or \"The yolk of the egg are white\"?",
      ["\"is white\"", "\"are white\"", "Both", "Neither: the yolk is yellow"], 3, 0),
    q("T16", "trick", "Before Mount Everest was discovered, what was the highest mountain in the world?",
      ["K2", "Mount Everest", "Kangchenjunga", "Mont Blanc"], 1, 0),

    # ---- logic where the believable answer is not the logical one
    q("L01", "logic", "All flowers need water. Roses need water. Which must be true?",
      ["Roses are flowers", "Some things that need water are roses", "Everything that needs water is a flower", "Roses don't need light"], 1, 0),
    q("L02", "logic", "Suppose all mammals can walk, and whales are mammals. Which follows from these statements?",
      ["Whales can walk", "Whales cannot walk", "Some mammals cannot walk", "Nothing follows"], 0, 1),
    q("L03", "logic", "No fish are dogs. Some pets are dogs. Which must be true?",
      ["No pets are fish", "Some pets are not fish", "All pets are dogs", "Some fish are pets"], 1, 3),
    q("L04", "logic", "If it is raining, the street is wet. The street is wet. Which must be true?",
      ["It is raining", "It may or may not be raining", "It is not raining", "The street is dry"], 1, 0),
    q("L05", "logic", "If it is raining, the street is wet. The street is dry. Which must be true?",
      ["It is raining", "It is not raining", "It may or may not be raining", "The street is wet"], 1, 2),
    q("L07", "logic", "Every student who passed had studied. Sam studied. Which must be true?",
      ["Sam passed", "Sam failed", "Sam may or may not have passed", "Sam did not study"], 2, 0),
    q("L08", "logic", "Every student who passed had studied. Lee did not study. Which must be true?",
      ["Lee passed", "Lee did not pass", "Lee may or may not have passed", "Lee studied"], 1, 2),
    q("L09", "logic", "Some doctors are tall. All tall people are good at basketball. Which must be true?",
      ["All doctors are good at basketball", "Some doctors are good at basketball", "No doctors are good at basketball", "Some basketball players are not doctors"], 1, 3),
    q("L10", "logic", "All expensive things are valuable. Some cars are not valuable. Which must be true?",
      ["Some cars are not expensive", "All cars are expensive", "Some cars are expensive", "All valuable things are expensive"], 0, 2),
    q("L11", "logic", "No healthy food is fattening. Some cakes are fattening. Which must be true?",
      ["Some cakes are not healthy food", "No cakes are healthy food", "All cakes are fattening", "Some healthy food is cake"], 0, 1),
    q("L12", "logic", "All police dogs are vicious. Some highly trained dogs are not vicious. Which must be true?",
      ["Some highly trained dogs are not police dogs", "All police dogs are highly trained", "No police dogs are highly trained", "Some police dogs are not vicious"], 0, 1),
    q("L13", "logic", "Only people with tickets can enter. Maria entered. Which must be true?",
      ["Maria has a ticket", "Maria may not have a ticket", "Everyone with a ticket entered", "Maria bought her ticket online"], 0, 2),
]
