import os,json
from openai import OpenAI
from dotenv import load_dotenv
from transcript import get_transcript_text

load_dotenv()
client=OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

def generate_quiz(transcript_txt,num_question=3)->list:
    system_prompt = f"""
        You are a quiz generator for a video tutor.
        Create {num_question} multiple-choice questions based ONLY on the transcript.
        Return ONLY valid JSON (no markdown, no extra text) in this exact format:
        {{
          "questions": [
            {{
              "question": "Question text?",
              "options": ["Option A", "Option B", "Option C", "Option D"],
              "correct_index": 0,
              "explanation": "Why this answer is correct based on the video."
            }}
          ]
        }}
    """

    user_prompt=f"Transcript:\n{transcript_txt}"

    response=client.chat.completions.create(
        model="nvidia/nemotron-3.5-lightning:free",
        messages=[
            {'role':'system','content':system_prompt},
            {'role':'user','content':user_prompt}
        ]
    )
    raw_text=response.choices[0].message.content.strip()

    if raw_text.startswith("```"):
        raw_text = raw_text.split("```")[1]
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]
        raw_text = raw_text.strip()

    data = json.loads(raw_text)
    return data["questions"]



if __name__ == "__main__":
    test_url = "https://www.youtube.com/watch?v=aircAruvnKk"
    transcript_slice = get_transcript_text(test_url, max_seconds=180)
    questions = generate_quiz(transcript_slice, num_question=3)

    score = 0
    for i, q in enumerate(questions, start=1):
        print(f"\nQ{i}: {q['question']}")
        for idx, opt in enumerate(q["options"]):
            print(f"  {idx}. {opt}")

        choice = int(input("Your answer (0-3): "))
        if choice == q["correct_index"]:
            print("Correct!")
            score += 1
        else:
            print(f"Wrong! Correct answer was {q['correct_index']}.")
        print("Explanation:", q["explanation"])

    print(f"\nFinal Score: {score}/{len(questions)}")