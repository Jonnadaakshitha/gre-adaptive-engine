import asyncio, httpx

BASE_URL = "http://127.0.0.1:8000"

QUESTIONS = [
    {"text": "If 3x + 6 = 21, what is the value of x?", "options": ["3","5","7","9"], "correct_answer": "5", "topic": "Algebra", "tags": ["linear equations"], "difficulty": 0.15},
    {"text": "Which of the following is a solution to x2 minus 5x + 6 = 0?", "options": ["1","2","4","5"], "correct_answer": "2", "topic": "Algebra", "tags": ["quadratic"], "difficulty": 0.35},
    {"text": "Solve for x: 2x2 minus 8 = 0", "options": ["x=2", "x=+-2", "x=4", "x=+-4"], "correct_answer": "x=+-2", "topic": "Algebra", "tags": ["quadratic", "roots"], "difficulty": 0.55},
    {"text": "A rectangle has length 8 and width 5. What is its area?", "options": ["26","40","13","80"], "correct_answer": "40", "topic": "Geometry", "tags": ["area"], "difficulty": 0.1},
    {"text": "A circle has radius 7. What is its area using pi equals 3.14?", "options": ["43.96","153.86","21.98","49"], "correct_answer": "153.86", "topic": "Geometry", "tags": ["circles","area"], "difficulty": 0.3},
    {"text": "Triangle ABC has angles 45 degrees and 75 degrees. What is the third angle?", "options": ["30","60","75","90"], "correct_answer": "60", "topic": "Geometry", "tags": ["triangles","angles"], "difficulty": 0.5},
    {"text": "What is the median of the set containing 3, 7, 9, 1, and 5?", "options": ["5","7","3","9"], "correct_answer": "5", "topic": "Statistics", "tags": ["median"], "difficulty": 0.2},
    {"text": "What percentage of data falls within one standard deviation in a normal distribution?", "options": ["50%","68%","95%","99.7%"], "correct_answer": "68%", "topic": "Statistics", "tags": ["normal distribution"], "difficulty": 0.45},
    {"text": "If P(A)=0.4 and P(B)=0.5 and P(A and B)=0.2, are A and B independent?", "options": ["Yes, P(AnB)=P(A)xP(B)","No, P(AnB) is not P(A)xP(B)","Cannot be determined","Yes, because P(A|B)=P(B)"], "correct_answer": "Yes, P(AnB)=P(A)xP(B)", "topic": "Statistics", "tags": ["probability","independence"], "difficulty": 0.7},
    {"text": "Choose the word most similar in meaning to EPHEMERAL:", "options": ["Eternal","Transient","Substantial","Vibrant"], "correct_answer": "Transient", "topic": "Verbal Reasoning", "tags": ["vocabulary","synonyms"], "difficulty": 0.3},
    {"text": "Choose the word most opposite in meaning to LOQUACIOUS:", "options": ["Talkative","Reserved","Anxious","Cheerful"], "correct_answer": "Reserved", "topic": "Verbal Reasoning", "tags": ["vocabulary","antonyms"], "difficulty": 0.4},
    {"text": "The scientist theory was met with blank, but evidence converted even the most blank critics. Choose the best pair.", "options": ["acclaim and ardent","skepticism and obstinate","indifference and passionate","hostility and malleable"], "correct_answer": "skepticism and obstinate", "topic": "Verbal Reasoning", "tags": ["text completion"], "difficulty": 0.8},
    {"text": "A bar chart shows Q1=200, Q2=250, Q3=300, Q4=350. What is the percentage increase from Q1 to Q4?", "options": ["50%","75%","100%","175%"], "correct_answer": "75%", "topic": "Data Interpretation", "tags": ["percentage change"], "difficulty": 0.25},
    {"text": "Company A holds 35% and Company C holds 20% of a 4 billion dollar market. By how many millions does A exceed C?", "options": ["400","500","600","700"], "correct_answer": "600", "topic": "Data Interpretation", "tags": ["percentages","arithmetic"], "difficulty": 0.5},
    {"text": "A data set has mean 50 and standard deviation 10. What range contains 95% of values in a normal distribution?", "options": ["40 to 60","30 to 70","20 to 80","45 to 55"], "correct_answer": "30 to 70", "topic": "Data Interpretation", "tags": ["normal distribution","standard deviation"], "difficulty": 0.65},
]

async def seed():
    async with httpx.AsyncClient(base_url=BASE_URL, timeout=30) as client:
        resp = await client.post("/questions/seed", json=QUESTIONS)
        if resp.status_code == 201:
            ids = resp.json()
            print(f"Seeded {len(ids)} questions successfully.")
        else:
            print(f"Failed [{resp.status_code}]: {resp.text}")

if __name__ == "__main__":
    asyncio.run(seed())
