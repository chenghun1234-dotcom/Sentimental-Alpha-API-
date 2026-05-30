import os
import json
import feedparser
from groq import Groq
from google import genai
from supabase import create_client, Client

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Key configuration from environment variables
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")

# Initialize clients
if not all([GROQ_API_KEY, GEMINI_API_KEY, SUPABASE_URL, SUPABASE_KEY]):
    print("Error: Missing required environment variables. Please check your .env file.")
    exit(1)

groq_client = Groq(api_key=GROQ_API_KEY)
# Initialize the new Google Gen AI client
gemini_client = genai.Client(api_key=GEMINI_API_KEY)
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def fetch_crypto_news():
    """Fetch recent news headlines via RSS."""
    # Placeholder RSS feed (CoinDesk)
    feed_url = "https://www.coindesk.com/arc/outboundfeeds/rss/"
    feed = feedparser.parse(feed_url)
    headlines = [entry.title for entry in feed.entries[:20]]
    return headlines

def analyze_vibe(text_data):
    """Deep but fast sentiment analysis using Groq (Llama 3)."""
    try:
        completion = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a crypto market analyst. Analyze the sentiment. Return JSON only."},
                {"role": "user", "content": f"Analyze the sentiment of this text: \"{text_data}\". Return JSON: {{\"score\": float, \"urgency\": \"high/medium/low\"}}"}
            ],
            response_format={"type": "json_object"}
        )
        return json.loads(completion.choices[0].message.content)
    except Exception as e:
        print(f"Groq logic error: {e}")
        return {"score": 0.0, "urgency": "low"}

def extract_market_themes(news_list):
    """Macro context analysis using Gemini Flash (2.5)."""
    try:
        prompt = f"""
        다음은 최근 암호화폐 뉴스 헤드라인입니다:
        {json.dumps(news_list, ensure_ascii=False)}
        
        시장의 지배적인 감정을 'Greed, Fear, Neutral, Confusion' 중 하나로 정의하고, 
        그 근거를 3문장으로 요약하세요. 'market_theme'도 한 문장으로 추출하세요.
        Return JSON format: {{"emotion": "...", "theme": "...", "summary": "..."}}
        """
        response = gemini_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        # Clean potential markdown from response
        clean_json = response.text.replace('```json', '').replace('```', '').strip()
        return json.loads(clean_json)
    except Exception as e:
        print(f"Gemini logic error: {e}")
        return {"emotion": "Neutral", "theme": "Stable", "summary": "No data available."}

def run_pipeline():
    print("Starting Sentimental-Alpha Collection Pipeline...")
    
    # 1. Fetch Data
    news = fetch_crypto_news()
    if not news:
        print("No news found.")
        return

    # 2. Daily Insight (Gemini)
    insights = extract_market_themes(news)
    print(f"Market Theme: {insights['theme']}")
    
    # Save Insights to Supabase
    supabase.table("market_insights").insert({
        "dominant_emotion": insights["emotion"],
        "market_theme": insights["theme"],
        "summary": insights["summary"],
        "evidence": news
    }).execute()

    # 3. Individual Vibe Check (Groq) - Taking the most recent 5 for real-time vibe
    total_score = 0
    valid_counts = 0
    for headline in news[:5]:
        vibe = analyze_vibe(headline)
        score = vibe.get("score", 0)
        total_score += score
        valid_counts += 1
        
        # Log to DB conforming to database schema
        supabase.table("sentiment_logs").insert({
            "symbol": "BTC",
            "sentiment_score": score,
            "vibe_label": vibe.get("urgency", "low"),
            "insight": headline,
            "metadata": {
                "source": "news",
                "urgency": vibe.get("urgency", "low"),
                "raw_text": headline
            }
        }).execute()

    # 4. Final Alpha Score Calculation
    avg_vibe = total_score / valid_counts if valid_counts > 0 else 0
    # Weighted calculation (simplified for now)
    final_score = avg_vibe * 0.7 + 0.3 # Base weight
    
    supabase.table("alpha_scores").insert({
        "final_score": final_score,
        "community_vibe": avg_vibe,
        "news_depth": 0.5, # Placeholder
        "volatility_adj": 0.0
    }).execute()

    print(f"Pipeline complete. Final Alpha Score: {final_score}")

if __name__ == "__main__":
    run_pipeline()
