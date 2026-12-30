import os
from openai import OpenAI
from dotenv import load_dotenv
from transcript import get_transcript_text


load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)
def ask_tutor(transcript_text: str, question: str, up_to_current_time: bool = False) -> str:
    system_prompt = """
        You are a helpful video tutor.
        Answer the user's question using ONLY the video transcript provided.
        Reference [MM:SS] timestamps when helpful.
    """
    if up_to_current_time is True:
        system_prompt=system_prompt+"The user has only watched up to this point. If the transcript does not cover the answer yet, say so clearly instead of guessing."

    user_prompt=f"""
        Transcript:
        {transcript_text}
        Question:
        {question}
    """
    response=client.chat.completions.create(
        model="nvidia/nemotron-3.5-lightning:free",
        messages=[
            {'role':'system','content':system_prompt},
            {'role':'user','content':user_prompt}
        ]
    )

    return response.choices[0].message.content

if __name__ == "__main__":
    test_url = "https://www.youtube.com/watch?v=aircAruvnKk"
    question = "What is a neuron in this video?"

    transcript_slice = get_transcript_text(test_url, max_seconds=120)
    answer = ask_tutor(transcript_slice, question, up_to_current_time=True)
    print(answer)