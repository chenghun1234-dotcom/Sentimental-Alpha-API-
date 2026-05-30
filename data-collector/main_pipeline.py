import os
import json
import feedparser
from groq import Groq
from google import genai
from supabase import create_client, Client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration (GitHub Secrets to be registered)
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY") # Use Service Role for DB writes

def get_sentiment_engine():
    print("Starting Sentimental-Alpha Main Pipeline...")
    
    # Authenticate clients
    if not all([GROQ_API_KEY, GEMINI_API_KEY, SUPABASE_URL, SUPABASE_KEY]):
        print("Error: Missing environment variables.")
        return

    groq_client = Groq(api_key=GROQ_API_KEY)
    gemini_client = genai.Client(api_key=GEMINI_API_KEY)
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

    # 1. Data Collection (RSS)
    rss_feeds = [
        "https://cointelegraph.com/rss", 
        "https://cryptopanic.com/news/rss/"
    ]
    news_titles = []
    print(f"Fetching news from {len(rss_feeds)} sources...")
    
    for url in rss_feeds:
        try:
            feed = feedparser.parse(url)
            news_titles.extend([entry.title for entry in feed.entries[:10]])
        except Exception as e:
            print(f"Error fetching RSS {url}: {e}")

    if not news_titles:
        print("No news found. Exiting.")
        return

    # 2. Groq: Ultra-fast Sentiment Quantification
    # Using llama-3.1-8b-instant as the modern high-speed replacement
    text_to_analyze = "\n".join(news_titles)
    print("Quantifying sentiment via Groq (Llama 3.1 8B)...")
    
    try:
        score_prompt = (
            "Analyze the overall market sentiment of these headlines. "
            "Return ONLY a JSON object: {\"score\": float (-1 to 1), \"label\": \"Bullish/Bearish/Neutral\"}. "
            f"Headlines: {text_to_analyze}"
        )
        completion = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": score_prompt}],
            response_format={"type": "json_object"}
        )
        sentiment_data = json.loads(completion.choices[0].message.content)
    except Exception as e:
        print(f"Groq engine error: {e}")
        sentiment_data = {"score": 0.0, "label": "Neutral"}

    # 3. Gemini: Strategic Deep Insight
    print("Extracting strategic insights via Gemini 2.5 Flash...")
    try:
        insight_prompt = f"""
        다음 뉴스 헤드라인 리스트를 바탕으로 암호화폐 투자자들을 위한 3문행 이내의 짧은 심리 분석 보고서를 작성해줘.
        현재 시장 감정 지표는 {sentiment_data['label']} 이고 점수는 {sentiment_data['score']} 입니다.
        
        Headlines:
        {text_to_analyze}
        """
        response = gemini_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=insight_prompt
        )
        insight_text = response.text
    except Exception as e:
        print(f"Gemini engine error: {e}")
        insight_text = "Market analysis currently unavailable."

    # 4. Supabase Storage
    print("Persisting metrics to Supabase...")
    try:
        supabase.table("sentiment_logs").insert({
            "symbol": "BTC",
            "sentiment_score": sentiment_data["score"],
            "vibe_label": sentiment_data["label"],
            "insight": insight_text,
            "sources_count": len(news_titles)
        }).execute()
        print("Successfully saved to database.")
    except Exception as e:
        print(f"Supabase update error: {e}")

if __name__ == "__main__":
    get_sentiment_engine()
