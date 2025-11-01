from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import re

app = FastAPI()

# Add CORS middleware to handle OPTIONS requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods including OPTIONS
    allow_headers=["*"],  # Allows all headers
)

# Define request and response models
class SentimentRequest(BaseModel):
    sentences: List[str]

class SentimentResult(BaseModel):
    sentence: str
    sentiment: str

class SentimentResponse(BaseModel):
    results: List[SentimentResult]

# Extended sentiment word lists
HAPPY_WORDS = {
    'love', 'excellent', 'great', 'amazing', 'wonderful', 'fantastic', 
    'good', 'best', 'awesome', 'perfect', 'beautiful', 'happy', 'joy',
    'delighted', 'excited', 'brilliant', 'outstanding', 'superb', 
    'terrific', 'fabulous', 'incredible', 'magnificent', 'lovely',
    'enjoy', 'enjoyed', 'enjoying', 'like', 'liked', 'positive',
    'glad', 'pleased', 'satisfied', 'thumbs up', '👍', '😊', '😃',
    'thank', 'thanks', 'appreciate', 'blessed', 'fun', 'nice',
    'better', 'improved', 'pleasant', 'delightful', 'marvelous',
    'recommended', 'recommend', 'worth', 'yay', 'hooray', 'yes',
    'success', 'successful', 'win', 'winning', 'winner', 'helpful',
    'useful', 'valuable', 'friendly', 'comfortable', 'easy', 'smooth',
    'reliable', 'quality', 'fine', 'well', 'nice', 'pretty', 'cool',
    'sweet', 'favorite', 'favourite', 'impressed', 'impressive'
}

SAD_WORDS = {
    'hate', 'terrible', 'awful', 'bad', 'worst', 'horrible', 'poor',
    'disappointing', 'disappointed', 'sad', 'depressed', 'unhappy',
    'miserable', 'tragic', 'unfortunately', 'regret', 'sorry', 
    'pathetic', 'useless', 'waste', 'sucks', 'annoying', 'frustrated',
    'angry', 'upset', 'disgusting', 'nasty', 'gross', 'dislike',
    'boring', 'dull', 'weak', 'fail', 'failed', 'failing', 'broken',
    'problem', 'issue', 'never', 'not good', 'not great', 'thumbs down',
    '👎', '😢', '😞', '😠', 'negative', 'rude', 'disrespectful',
    'worse', 'inferior', 'lacking', 'mediocre', 'subpar', 'unacceptable',
    'disappointing', 'defective', 'faulty', 'inadequate', 'lacking',
    'unfortunate', 'trouble', 'difficult', 'hard', 'complicated',
    'confusing', 'unclear', 'slow', 'expensive', 'overpriced',
    'cheap', 'flimsy', 'unreliable', 'frustrating', 'annoyed',
    'concerned', 'worried', 'doubt', 'questionable', 'unsure',
    'wrong', 'incorrect', 'error', 'mistake', 'miss', 'disappoint',
    'concern', 'worry', 'fear', 'scared', 'afraid', 'anxious',
    'disaster', 'catastrophe', 'nightmare', 'crisis', 'damage',
    'harmful', 'hurt', 'pain', 'suffer', 'suffering', 'loss'
}

# Negative phrases that indicate sadness
NEGATIVE_PHRASES = [
    "not good", "not great", "not happy", "not satisfied", "not working",
    "doesn't work", "did not work", "does not work", "don't like",
    "didn't like", "not recommend", "would not", "wouldn't recommend",
    "waste of", "not worth", "no good", "not impressed", "not helpful",
    "could be better", "needs improvement", "fell short", "let down"
]

# Positive phrases
POSITIVE_PHRASES = [
    "not bad", "not terrible", "not awful", "not horrible", 
    "better than", "loved it", "love it", "highly recommend",
    "would recommend", "must have", "can't wait", "so good",
    "very good", "really good", "pretty good", "quite good"
]

def analyze_sentiment(sentence: str) -> str:
    """
    Analyze sentiment of a sentence using enhanced rule-based approach.
    Returns: 'happy', 'sad', or 'neutral'
    """
    # Convert to lowercase for analysis
    text = sentence.lower()
    
    # Check for positive phrases first
    for phrase in POSITIVE_PHRASES:
        if phrase in text:
            return "happy"
    
    # Check for negative phrases
    for phrase in NEGATIVE_PHRASES:
        if phrase in text:
            return "sad"
    
    # Remove punctuation for word matching
    words = re.findall(r'\b\w+\b', text)
    word_set = set(words)
    
    # Count sentiment words
    happy_count = len(word_set & HAPPY_WORDS)
    sad_count = len(word_set & SAD_WORDS)
    
    # Check for negations with sentiment words
    negation_words = {'not', 'no', 'never', 'neither', 'nor', 'nobody', 'nothing', 'none', "n't", 'dont', 'doesn', 'didn', 'wouldn', 'couldn', 'shouldn'}
    
    # Look for negation + sentiment pattern
    text_words = text.split()
    for i in range(len(text_words) - 1):
        if any(neg in text_words[i] for neg in negation_words):
            next_word = re.sub(r'[^\w]', '', text_words[i + 1])
            if next_word in HAPPY_WORDS:
                sad_count += 2  # "not good" is sad
            elif next_word in SAD_WORDS:
                happy_count += 1  # "not bad" is somewhat positive
    
    # Check for exclamation marks (often indicate strong emotion)
    if '!' in sentence:
        if happy_count > 0:
            happy_count += 1
        elif sad_count > 0:
            sad_count += 1
    
    # Check for question marks with concern words
    if '?' in sentence and any(word in word_set for word in ['why', 'what', 'wrong', 'problem', 'issue']):
        sad_count += 1
    
    # Determine sentiment based on counts with lower threshold
    if happy_count > sad_count:
        return "happy"
    elif sad_count > happy_count:
        return "sad"
    elif happy_count > 0 or sad_count > 0:
        # If there's a tie but both have sentiment words, use context
        if happy_count > 0:
            return "happy"
        else:
            return "sad"
    else:
        return "neutral"

@app.post("/sentiment", response_model=SentimentResponse)
async def batch_sentiment_analysis(request: SentimentRequest):
    """
    Analyze sentiment for multiple sentences.
    Returns results in the same order as input.
    """
    results = []
    
    for sentence in request.sentences:
        sentiment = analyze_sentiment(sentence)
        results.append(SentimentResult(sentence=sentence, sentiment=sentiment))
    
    return SentimentResponse(results=results)

@app.options("/sentiment")
async def options_sentiment():
    """Handle OPTIONS preflight requests"""
    return {"message": "OK"}

@app.get("/")
async def root():
    return {"message": "Sentiment Analysis API. Use POST /sentiment to analyze sentences."}

# For running with uvicorn
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)