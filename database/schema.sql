-- Sentimental-Alpha API Database Schema

-- Table for storing granular sentiment data from various sources
CREATE TABLE sentiment_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMPTZ DEFAULT now(),
    source TEXT NOT NULL, -- 'reddit', 'twitter', 'news'
    raw_text TEXT,
    sentiment_score FLOAT NOT NULL, -- -1.0 to 1.0
    urgency TEXT, -- 'high', 'medium', 'low'
    metadata JSONB -- store extra details like source URL or specific weights
);

-- Table for aggregated daily/hourly market insights (Gemini-generated)
CREATE TABLE market_insights (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMPTZ DEFAULT now(),
    target_date DATE DEFAULT CURRENT_DATE,
    dominant_emotion TEXT, -- 'Greed', 'Fear', 'Neutral', 'Confusion'
    market_theme TEXT,
    summary TEXT,
    evidence JSONB -- list of news headlines used for this insight
);

-- Table for the final calculated Sentimental-Alpha score
CREATE TABLE alpha_scores (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    timestamp TIMESTAMPTZ DEFAULT now(),
    final_score FLOAT NOT NULL,
    community_vibe FLOAT,
    news_depth FLOAT,
    volatility_adj FLOAT,
    provider TEXT DEFAULT 'Sentimental-Alpha-v1'
);

-- Index for fast time-series retrieval
CREATE INDEX idx_sentiment_logs_created_at ON sentiment_logs (created_at DESC);
CREATE INDEX idx_alpha_scores_timestamp ON alpha_scores (timestamp DESC);
