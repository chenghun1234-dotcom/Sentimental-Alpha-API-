-- Sentimental-Alpha API Database Schema (Refined)

-- Table for storing aggregated sentiment data per symbol
CREATE TABLE sentiment_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMPTZ DEFAULT now(),
    symbol TEXT NOT NULL DEFAULT 'BTC',
    sentiment_score FLOAT NOT NULL, -- -1.0 to 1.0
    vibe_label TEXT, -- e.g., 'Bullish', 'Bearish', 'Neutral'
    insight TEXT, -- Gemini-generated qualitative analysis
    sources_count INT DEFAULT 0,
    metadata JSONB -- store extra details if needed
);

-- Table for qualitative insights (Legacy or high-level context)
CREATE TABLE market_insights (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMPTZ DEFAULT now(),
    target_date DATE DEFAULT CURRENT_DATE,
    dominant_emotion TEXT, 
    market_theme TEXT,
    summary TEXT,
    evidence JSONB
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
CREATE INDEX idx_sentiment_logs_symbol ON sentiment_logs (symbol);
CREATE INDEX idx_alpha_scores_timestamp ON alpha_scores (timestamp DESC);
