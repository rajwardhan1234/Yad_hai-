import os
from openai import OpenAI
from dotenv import load_dotenv
from transcript import get_transcript_text


load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

max_recent=4
def summarise_history(older_messages:list[dict])->str:
    formated="\n".join(f"{old_msg['role']}:{old_msg['content']} " for old_msg in older_messages)

    response=client.chat.completions.create(
            model="nvidia/nemotron-3.5-lightning:free",
            messages=[{"role":"system",
                      "content":"summarize this student teacher convo in 5 to 6 bullet points ,Keep key concepts, questions asked, and any points of confusion."},
                      {"role":"user",
                       "content":formated}]

        )
    return response.choices[0].message.content


def ask_tutor(transcript_text: str, question: str, history:list[dict] | None=None,up_to_current_time: bool = False) -> str:
    system_prompt = """
        You are a helpful video tutor.
        Answer the user's question using ONLY the video transcript provided.
        Reference [MM:SS] timestamps when helpful.
        Reffer convo shared by user to ans if its not empty
    """
    if up_to_current_time is True:
        system_prompt=system_prompt+"The user has only watched up to this point. If the transcript does not cover the answer yet, say so clearly instead of guessing."

    user_prompt=f"""
        Transcript:
        {transcript_text}
        Question:
        {question}
        convo:
        {history}
    """
    messages = [
        {"role": "system", "content": f"{system_prompt}\n\nTranscript:\n{transcript_text}"}
    ]
    system_content = f"{system_prompt}\n\nTranscript:\n{transcript_text}"
    if history and len(history)>max_recent:
        older=history[:-max_recent]
        recent=history[-max_recent:]
        summary=summarise_history(older)
        system_content += f"\n\nSummary of earlier conversation:\n{summary}"
    else:
        recent = history or []
    messages = [{"role": "system", "content": system_content}]
    messages.extend(recent)
    messages.append({"role": "user", "content": question})

    response=client.chat.completions.create(
        model="nvidia/nemotron-3.5-lightning:free",
        messages=messages
    )

    return response.choices[0].message.content



if __name__ == "__main__":
    test_url = "https://www.youtube.com/watch?v=aircAruvnKk"
    transcript_slice = get_transcript_text(test_url, max_seconds=120)
    history=[]
    while(1):
        question=input('give your Q if none then write Quit : \n')
        if question.strip().lower()=="quit" :
            break;
        else:
            answer = ask_tutor(transcript_slice, question,history, up_to_current_time=True)
            print(answer)
            history.append({"role": "user", "content": question})
            history.append({"role": "assistant", "content": answer})