from urllib.parse import urlparse, parse_qs
from youtube_transcript_api import YouTubeTranscriptApi

def extract_video_id(url_or_id: str) -> str:
    url_or_id = url_or_id.strip()
    parsed = urlparse(url_or_id)

    if not parsed.scheme:
        return url_or_id

    if "youtu.be" in parsed.netloc:
        video_id = parsed.path.lstrip("/").split("/")[0]
        if video_id:
            return video_id

    if "youtube.com" in parsed.netloc:

        query_v = parse_qs(parsed.query).get("v")
        if query_v:
            return query_v[0]

        parts = parsed.path.strip("/").split("/")
        if len(parts) >= 2 and parts[0] in ("shorts", "embed", "live"):
            return parts[1]

    raise ValueError(f"Could not extract a YouTube video ID from: {url_or_id}")

def fetch_transcript(video_id: str, languages: list[str] | None = None):
    
    ytt_api=YouTubeTranscriptApi()
    if languages==None:
        languages=["en", "en-US", "en-GB"]
    transcript=ytt_api.fetch(video_id,languages=languages)
    return transcript

def format_transcript(snippets, max_seconds: float | None = None) -> str:
    lines=[];
    for snip in snippets :
        if max_seconds is not None and snip.start>max_seconds :
            break;
        mins, secs = divmod(int(snip.start), 60)
        line = f"[{mins:02d}:{secs:02d}] {snip.text}"
        lines.append(line)
    return "\n".join(lines)

def get_transcript_text(url_or_id:str,max_seconds:float | None=None)->str:
    video_id = extract_video_id(url_or_id)
    snippets = fetch_transcript(video_id)
    return format_transcript(snippets, max_seconds=max_seconds)

if __name__ == "__main__":
    test_url = "https://www.youtube.com/watch?v=aircAruvnKk"  # 3Blue1Brown Neural Networks

    print("=== UP TO 60 SECONDS ===")
    print(get_transcript_text(test_url, max_seconds=60))
    
    print("\n=== WHOLE VIDEO (length) ===")
    full_text = get_transcript_text(test_url, max_seconds=None)
    print(f"Total characters: {len(full_text)}")