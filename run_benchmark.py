#!/usr/bin/env python3
# @owner: Sahil Sharma <sahil.sitaram.sharma@gmail.com>
# @fingerprint: a250b2d9-a7e8-4179-a2be-043d5dcaed7e
# @repo: https://github.com/sHARMA29IND/memoryos
# @license: MIT
"""
100-question single-batch benchmark using MemoryOS's OpenAI-compatible LLM provider.
All 100 questions are sent in ONE request — no chunking, no round-trips.
Connects via llama-server on localhost:8088 (OpenAI-compatible endpoint).
"""

import json
import time
import httpx
from datetime import datetime

API_URL = "http://127.0.0.1:8088/v1/chat/completions"

QUESTIONS = """Answer all 100 questions below. Number each answer exactly as the question is numbered. Be concise but complete. For creative/story questions, write freely. For math/logic, show the answer clearly.

--- MATH ---
1. What is 17 × 23?
2. What is the square root of 144?
3. A train travels 60 mph for 2.5 hours. How far does it go?
4. What is 15% of 240?
5. Solve: 3x + 7 = 22. What is x?
6. What is 2 to the power of 10?
7. A rectangle is 8 cm wide and 13 cm long. What is its area?
8. What is the next prime number after 17?
9. Convert 0.375 to a fraction in simplest form.
10. If you flip a fair coin 3 times, what is the probability of getting all heads?
11. What is the sum of angles in a triangle?
12. Simplify (4² + 3²) and find its square root.
13. A shop sells 3 apples for $1.20. How much do 7 apples cost?
14. What is 1000 divided by 8?
15. If 5 workers finish a job in 6 days, how many days would 10 workers take?

--- LOGIC & REASONING ---
16. All birds have wings. Penguins are birds. Do penguins have wings?
17. If today is Wednesday, what day is it 100 days from now?
18. A bat and ball cost $1.10 total. The bat costs $1 more than the ball. How much does the ball cost?
19. You have a 3-litre jug and a 5-litre jug. How do you measure exactly 4 litres?
20. 23 people are in a room. Is the probability two share a birthday above or below 50%?
21. I have two coins totalling 30 cents. One is not a nickel. What are the two coins?
22. A doctor's son's father is not the doctor. How is this possible?
23. If all Zogs are Mogs, and some Mogs are Fogs, are some Zogs definitely Fogs?
24. A snail climbs 3 feet up a 10-foot wall each day but slides back 2 feet each night. How many days to reach the top?
25. What comes next in this sequence: 2, 6, 12, 20, 30, ?
26. You have 3 light switches. One controls a bulb in the next room. How do you find which one with only one trip?
27. A man says: 'Brothers and sisters I have none, but that man's father is my father's son.' Who is in the portrait?
28. If you overtake the person in second place in a race, what position are you in?
29. There are 12 balls; one is heavier. What is the minimum number of balance-scale weighings to find it?
30. A rooster lays an egg on a 45-degree pitched roof. Which way does it roll?

--- GENERAL KNOWLEDGE ---
31. What is the capital of Australia?
32. Who wrote Pride and Prejudice?
33. What element has the chemical symbol Fe?
34. In what year did World War II end?
35. What is the longest river in the world?
36. How many bones are in the adult human body?
37. What planet is closest to the Sun?
38. Who painted the Mona Lisa?
39. What gas do plants absorb during photosynthesis?
40. What is the approximate speed of light in km/s?
41. What language has the most native speakers in the world?
42. In which city is the Eiffel Tower?
43. What is the smallest country in the world by area?
44. What is the powerhouse of the cell?
45. Who was the first person to walk on the Moon?
46. What is the hardest natural substance on Earth?
47. How many continents are there on Earth?
48. What is the chemical formula for water?
49. In which ocean is the Mariana Trench?
50. What is the largest bone in the human body?

--- CODING & TECH ---
51. Write a Python one-liner to reverse a string s.
52. What does the git stash command do?
53. What is a REST API?
54. In Python, what is the difference between a list and a tuple?
55. Write a Python function that returns True if a number is prime.
56. What does CSS stand for?
57. What is the time complexity of binary search?
58. What is a Docker container?
59. In SQL, what is the difference between WHERE and HAVING?
60. Write a JavaScript function to check if a string is a palindrome.
61. What is a race condition in multithreading?
62. What does HTTP status code 404 mean?
63. What is the difference between == and === in JavaScript?
64. Explain what a webhook is in one sentence.
65. What is the purpose of an index in a database?

--- CREATIVE WRITING ---
66. Write a two-sentence horror story set in a library.
67. Describe the smell of rain in three vivid sentences.
68. Write a haiku about a programmer at 3am.
69. Give a villain a memorable one-line introduction.
70. Write the opening sentence of a noir detective novel.
71. Describe a city that runs entirely on dreams as its power source — two sentences.
72. Write a short 4-line poem about artificial intelligence.
73. Give a name and two-sentence backstory for a character who collects broken clocks.
74. Write a 4-message text exchange between a time traveller and their past self.
75. Describe the last meal of an astronaut before a one-way mission to Mars.
76. Write a job posting for a dragon tamer (3-4 sentences).
77. In one paragraph, write a scene where two strangers realize they have been living parallel lives.
78. Give a pirate ship a name and explain what makes it legendary, in three sentences.

--- STORYTELLING & GAME DESIGN ---
79. Give a three-act structure outline for a story about a street musician who discovers she can hear people's regrets.
80. Create a 5-room dungeon for a tabletop RPG, one sentence per room.
81. Write a brief game design document for a mobile puzzle game involving mirrors and light beams.
82. Name three unexpected twists for a heist story where nothing goes as planned.
83. Design a simple card game for 2-4 players using a standard deck, in one paragraph.
84. Create a hero and antagonist for a story set on a generation ship heading to a distant star. Two sentences each.
85. Outline a 7-day survival plan for someone stranded on a deserted island.
86. Write a brief marketing pitch for a fictional product: memory paint that changes colour based on your mood.
87. Design a character progression system for an RPG where players grow by losing things, not gaining them.
88. Give five side-quest ideas for a fantasy game set in an underwater kingdom.
89. Write a myth that explains why the sky turns red at sunset — three paragraphs.
90. Plan a 3-episode podcast series about unsolved mysteries of everyday life.
91. Create a world-building detail: what do people in a city without shadows eat for breakfast, and why?
92. Write a brief manifesto for a secret society that believes maps are lies.

--- PHILOSOPHY & OPINION ---
93. Is it ethical to lie to protect someone's feelings? One paragraph.
94. If a ship has every plank replaced over time, is it still the same ship? Answer briefly.
95. What is the most important invention in human history, and why — two sentences?
96. If you could remove one human cognitive bias, which would you remove and why?
97. Is it possible to be truly objective? Three sentences.
98. What is the difference between intelligence and wisdom?
99. If you could have one completely useless-in-a-fight superpower, what would it be and what would you do with it?
100. What would a world without boredom look like, in two sentences?"""


def run():
    print("=" * 70)
    print("  kimi-vl × MemoryOS — 100-Question Single-Batch Benchmark")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("  Sending all 100 questions in ONE request...")
    print("=" * 70)

    payload = {
        "model": "kimi-vl",
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a helpful assistant. Answer every question directly and concisely. "
                    "Do NOT use internal monologue or thinking steps. "
                    "Go straight to the answer for each numbered question."
                ),
            },
            {"role": "user", "content": QUESTIONS},
        ],
        "max_tokens": 12000,
        "temperature": 0.7,
        "stream": False,
    }

    t0 = time.time()
    with httpx.Client(timeout=1200) as client:
        resp = client.post(API_URL, json=payload)
        resp.raise_for_status()

    elapsed = round(time.time() - t0, 1)
    data = resp.json()
    response_text = data["choices"][0]["message"]["content"]

    # Strip <think> block if present
    if "</think>" in response_text:
        response_text = response_text.split("</think>", 1)[-1].strip()

    usage = data.get("usage", {})

    print(f"\n✓ Completed in {elapsed}s")
    print(f"  Prompt tokens   : {usage.get('prompt_tokens', 'n/a')}")
    print(f"  Response tokens : {usage.get('completion_tokens', 'n/a')}")
    print()
    print("─" * 70)
    print("MODEL RESPONSES:")
    print("─" * 70)
    print(response_text)

    # Save full results
    output = {
        "benchmark": "kimi-vl 100-Question Single-Batch Test via MemoryOS LLM Provider",
        "model": "kimi-vl Q4_K_M (local, llama-server OpenAI-compat API)",
        "api_url": API_URL,
        "timestamp": datetime.now().isoformat(),
        "elapsed_seconds": elapsed,
        "token_usage": usage,
        "questions_prompt": QUESTIONS,
        "model_response": response_text,
    }

    out_path = "/home/sahil/memoryos/ai_benchmark_100.json"
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)

    print(f"\n{'=' * 70}")
    print(f"Results saved → {out_path}")
    print(f"{'=' * 70}")


if __name__ == "__main__":
    run()
