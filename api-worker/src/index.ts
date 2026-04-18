import { Hono } from 'hono'
import { createClient } from '@supabase/supabase-js'

type Bindings = {
  SUPABASE_URL: string
  SUPABASE_ANON_KEY: string
  GROQ_API_KEY: string
}

const app = new Hono<{ Bindings: Bindings }>()

// Middleware to inject Supabase client
const getSupabase = (env: Bindings) => {
  return createClient(env.SUPABASE_URL, env.SUPABASE_ANON_KEY)
}

app.get('/', (c) => {
  return c.json({
    message: "Welcome to Sentimental-Alpha API",
    version: "v1.0.0",
    status: "operational"
  })
})

// Basic / Pro Tier: Fetch latest pre-calculated score
app.get('/v1/sentiment', async (c) => {
  const supabase = getSupabase(c.env)
  
  const { data, error } = await supabase
    .from('alpha_scores')
    .select('*')
    .order('timestamp', { ascending: false })
    .limit(1)
    .single()

  if (error) return c.json({ error: error.message }, 500)
  
  return c.json({
    score: data.final_score,
    community_vibe: data.community_vibe,
    timestamp: data.timestamp,
    provider: "Sentimental-Alpha-v1"
  })
})

// Pro / Ultra Tier: Fetch qualitative insights
app.get('/v1/insights', async (c) => {
  const supabase = getSupabase(c.env)
  
  const { data, error } = await supabase
    .from('market_insights')
    .select('*')
    .order('created_at', { ascending: false })
    .limit(1)
    .single()

  if (error) return c.json({ error: error.message }, 500)
  
  return c.json({
    emotion: data.dominant_emotion,
    theme: data.market_theme,
    summary: data.summary,
    timestamp: data.created_at
  })
})

// Ultra Tier: Ultra-low latency real-time analysis
app.post('/v1/analyze', async (c) => {
  const { text } = await c.req.json()
  if (!text) return c.json({ error: "Text is required" }, 400)

  // Fast inference using Groq
  try {
    const response = await fetch("https://api.groq.com/openai/v1/chat/completions", {
      method: "POST",
      headers: {
        "Authorization": `Bearer ${c.env.GROQ_API_KEY}`,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        model: "llama-3.3-70b-versatile",
        messages: [
            {"role": "system", "content": "Analyze sentiment of the following crypto text. Return JSON: {\"score\": float, \"urgency\": \"high/medium/low\"}"},
            {"role": "user", "content": text}
        ],
        response_format: { type: "json_object" }
      })
    })

    const result = await response.json()
    return c.json({
      analysis: JSON.parse(result.choices[0].message.content),
      latency: "ultra-low",
      provider: "Groq-Cerebras-Hybrid"
    })
  } catch (err) {
    return c.json({ error: "Inference failed" }, 500)
  }
})

export default app
