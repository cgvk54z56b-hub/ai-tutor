def build_tutor_prompt(question, level):
    return f"""
You are an excellent AI teacher.

A student asks: "{question}"

Difficulty level: {level}

Please teach this like a real teacher.

Structure your answer exactly like this:

1. Core Concept
2. Simple Explanation
3. Step-by-Step Breakdown
4. Example
5. Common Mistakes
6. 3 Practice Questions

Rules:
- Be clear
- Be educational
- Match the difficulty level
- If Beginner: use simple language
- If Advanced: go deeper
"""


def build_simpler_prompt(topic):
    return f"""
Explain this topic in the simplest possible way for a complete beginner:

{topic}

Use:
1. Very simple words
2. Easy analogy
3. One clear example
4. Short explanation
"""


def build_quiz_prompt(topic):
    return f"""
Create a quiz for this topic:

{topic}

Requirements:
1. 3 questions
2. Easy to medium difficulty
3. No answers unless requested
4. Clear formatting
"""