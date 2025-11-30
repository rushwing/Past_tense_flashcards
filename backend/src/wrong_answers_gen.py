"""
Generate realistic wrong answers for past tense verb quiz.

This module creates plausible but incorrect past tense forms by applying
common English verb conjugation rules incorrectly. This makes the quiz
more challenging and educational by testing real understanding of irregular
verbs and proper conjugation rules.
"""

import random


def generate_wrong_answers(base_form, correct_past_tense, count=3):
    """
    Generate realistic wrong answers for a verb's past tense.

    Args:
        base_form: The base form of the verb (e.g., "go", "play")
        correct_past_tense: The correct past tense (e.g., "went", "played")
        count: Number of wrong answers to generate (default: 3)

    Returns:
        List of wrong answers (strings)

    Examples:
        >>> generate_wrong_answers("go", "went", 3)
        ['goed', 'god', 'goes']
        >>> generate_wrong_answers("play", "played", 3)
        ['playyed', 'playd', 'playied']
    """
    wrong_forms = set()

    # Get the last character of the base form
    last_char = base_form[-1] if base_form else ''
    last_two = base_form[-2:] if len(base_form) >= 2 else base_form

    # Strategy 1: Simply add "ed" (ignoring special rules)
    if not base_form.endswith('e'):
        wrong_forms.add(base_form + "ed")

    # Strategy 2: Just add "d" (works for words ending in 'e', wrong for others)
    if not base_form.endswith('e'):
        wrong_forms.add(base_form + "d")

    # Strategy 3: Double the last consonant and add "ed" (even when wrong)
    if last_char not in 'aeiou' and last_char.isalpha():
        wrong_forms.add(base_form + last_char + "ed")

    # Strategy 4: Change y to "ied" (even when not needed)
    if not base_form.endswith('y'):
        # Add anyway to create confusion
        wrong_forms.add(base_form + "ied")

    # Strategy 5: Change last vowel to 'a' + 'd/t' (common irregular pattern misapplication)
    for i in range(len(base_form) - 1, -1, -1):
        if base_form[i] in 'eio':
            # e.g., "go" -> "gat", "see" -> "sat"
            wrong_forms.add(base_form[:i] + 'a' + base_form[i+1:] + random.choice(['d', 't']))
            break

    # Strategy 6: Simply change the last character
    if last_char in 'aeiou':
        # e.g., "go" -> "god", "see" -> "seet"
        wrong_forms.add(base_form[:-1] + random.choice(['d', 't', 's']))

    # Strategy 7: Add common irregular endings incorrectly
    irregular_endings = ['t', 'nt', 'pt', 'ught', 'ank']
    for ending in irregular_endings:
        if len(base_form) > 2:
            # Replace last 1-2 chars with irregular ending
            wrong_forms.add(base_form[:-random.randint(1, 2)] + ending)

    # Strategy 8: Drop last letter and add "ed"
    if len(base_form) > 3:
        wrong_forms.add(base_form[:-1] + "ed")

    # Strategy 9: Duplicate a vowel (common spelling mistake)
    for i in range(len(base_form)):
        if base_form[i] in 'aeiou':
            wrong_forms.add(base_form[:i+1] + base_form[i] + base_form[i+1:] + "ed")
            break

    # Strategy 10: Add "s" (confusing with third-person singular)
    wrong_forms.add(base_form + "s")

    # Remove the correct answer if accidentally generated
    wrong_forms.discard(correct_past_tense)

    # Remove the base form itself
    wrong_forms.discard(base_form)

    # Remove any empty strings or too-short answers
    wrong_forms = {w for w in wrong_forms if w and len(w) >= 2}

    # Convert to list and ensure we have enough options
    wrong_list = list(wrong_forms)

    # If we don't have enough wrong answers, add some generic variations
    while len(wrong_list) < count:
        variations = [
            base_form + "t",
            base_form[:-1] + "t" if len(base_form) > 2 else base_form + "t",
            base_form + "en",
            base_form[:-1] + "en" if len(base_form) > 2 else base_form + "en",
            base_form + "n",
        ]
        for var in variations:
            if var not in wrong_list and var != correct_past_tense:
                wrong_list.append(var)
                if len(wrong_list) >= count * 3:  # Generate extra pool
                    break

    # Randomly select the requested number
    if len(wrong_list) > count:
        return random.sample(wrong_list, count)
    else:
        return wrong_list[:count]


def test_generator():
    """Test the wrong answer generator with common verbs."""
    test_cases = [
        ("go", "went"),
        ("play", "played"),
        ("eat", "ate"),
        ("watch", "watched"),
        ("run", "ran"),
        ("see", "saw"),
        ("make", "made"),
        ("take", "took"),
    ]

    print("Testing Wrong Answer Generator:")
    print("=" * 60)
    for base, correct in test_cases:
        wrong = generate_wrong_answers(base, correct, 3)
        print(f"{base} -> {correct}")
        print(f"  Wrong answers: {wrong}")
        print()


if __name__ == "__main__":
    test_generator()
