"""
Sentiment Analysis Module
Provides sentiment analysis for agent responses and content
"""

import re
from typing import Dict, Any, List, Tuple
from datetime import datetime
from utils.logger import setup_logger

logger = setup_logger(__name__)

class SentimentAnalyzer:
    """Basic sentiment analysis using rule-based approach"""
    
    def __init__(self):
        self.sentiment_lexicon = self._init_sentiment_lexicon()
        self.analysis_history = []
        self.analysis_count = 0
    
    def _init_sentiment_lexicon(self) -> Dict[str, Dict[str, Any]]:
        """Initialize sentiment lexicon with word scores"""
        return {
            'positive': {
                'words': [
                    'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic',
                    'love', 'like', 'enjoy', 'happy', 'pleased', 'satisfied',
                    'success', 'successful', 'perfect', 'brilliant', 'awesome',
                    'delighted', 'thrilled', 'excited', 'optimistic', 'confident',
                    'beautiful', 'remarkable', 'outstanding', 'impressive', 'superb'
                ],
                'score_range': (0.5, 1.0),
                'intensifiers': ['very', 'extremely', 'incredibly', 'absolutely']
            },
            'negative': {
                'words': [
                    'bad', 'terrible', 'awful', 'horrible', 'disgusting', 'hate',
                    'dislike', 'angry', 'sad', 'disappointed', 'frustrated', 'annoyed',
                    'failure', 'failed', 'error', 'problem', 'issue', 'wrong',
                    'broken', 'useless', 'worthless', 'pathetic', 'ridiculous',
                    'stupid', 'dumb', 'idiotic', 'catastrophic', 'disaster'
                ],
                'score_range': (-1.0, -0.5),
                'intensifiers': ['very', 'extremely', 'incredibly', 'absolutely']
            },
            'neutral': {
                'words': [
                    'okay', 'ok', 'fine', 'normal', 'average', 'standard',
                    'regular', 'typical', 'usual', 'moderate', 'fair',
                    'adequate', 'acceptable', 'reasonable', 'decent'
                ],
                'score_range': (-0.2, 0.2)
            }
        }
    
    def analyze(self, text: str) -> str:
        """Analyze sentiment of text and return sentiment label"""
        self.analysis_count += 1
        
        try:
            # Perform sentiment analysis
            sentiment_score, details = self._calculate_sentiment_score(text)
            sentiment_label = self._score_to_label(sentiment_score)
            
            # Record analysis
            analysis_record = {
                'analysis_id': self.analysis_count,
                'timestamp': datetime.utcnow().isoformat(),
                'text_length': len(text),
                'sentiment_score': sentiment_score,
                'sentiment_label': sentiment_label,
                'details': details
            }
            
            self.analysis_history.append(analysis_record)
            
            logger.info(f"Sentiment analysis #{self.analysis_count}: {sentiment_label} (score: {sentiment_score:.3f})")
            
            return sentiment_label
            
        except Exception as e:
            logger.error(f"Sentiment analysis error: {e}")
            return 'neutral'
    
    def analyze_detailed(self, text: str) -> Dict[str, Any]:
        """Perform detailed sentiment analysis with full results"""
        self.analysis_count += 1
        
        try:
            sentiment_score, details = self._calculate_sentiment_score(text)
            sentiment_label = self._score_to_label(sentiment_score)
            confidence = self._calculate_confidence(sentiment_score, details)
            
            return {
                'sentiment': sentiment_label,
                'score': sentiment_score,
                'confidence': confidence,
                'details': details,
                'text_stats': self._get_text_stats(text),
                'analysis_id': self.analysis_count,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Detailed sentiment analysis error: {e}")
            return {
                'sentiment': 'neutral',
                'score': 0.0,
                'confidence': 0.0,
                'error': str(e)
            }
    
    def _calculate_sentiment_score(self, text: str) -> Tuple[float, Dict[str, Any]]:
        """Calculate sentiment score and analysis details"""
        if not text.strip():
            return 0.0, {'reason': 'empty_text'}
        
        # Preprocessing
        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)
        
        if not words:
            return 0.0, {'reason': 'no_words'}
        
        # Score calculation
        positive_score = 0.0
        negative_score = 0.0
        neutral_score = 0.0
        
        positive_words = []
        negative_words = []
        neutral_words = []
        
        # Analyze each word
        for i, word in enumerate(words):
            word_sentiment = self._get_word_sentiment(word)
            
            if word_sentiment['category'] == 'positive':
                score = word_sentiment['base_score']
                
                # Check for intensifiers
                if i > 0 and words[i-1] in self.sentiment_lexicon['positive']['intensifiers']:
                    score *= 1.5
                
                positive_score += score
                positive_words.append(word)
                
            elif word_sentiment['category'] == 'negative':
                score = abs(word_sentiment['base_score'])
                
                # Check for intensifiers
                if i > 0 and words[i-1] in self.sentiment_lexicon['negative']['intensifiers']:
                    score *= 1.5
                
                negative_score += score
                negative_words.append(word)
                
            elif word_sentiment['category'] == 'neutral':
                neutral_score += abs(word_sentiment['base_score'])
                neutral_words.append(word)
        
        # Calculate final score
        total_words = len(words)
        final_score = (positive_score - negative_score) / total_words
        
        # Normalize score to [-1, 1] range
        final_score = max(-1.0, min(1.0, final_score))
        
        details = {
            'total_words': total_words,
            'positive_words': positive_words,
            'negative_words': negative_words,
            'neutral_words': neutral_words,
            'positive_score': positive_score,
            'negative_score': negative_score,
            'neutral_score': neutral_score,
            'final_score': final_score
        }
        
        return final_score, details
    
    def _get_word_sentiment(self, word: str) -> Dict[str, Any]:
        """Get sentiment information for a single word"""
        # Check positive words
        if word in self.sentiment_lexicon['positive']['words']:
            return {
                'category': 'positive',
                'base_score': 0.7,
                'found': True
            }
        
        # Check negative words
        if word in self.sentiment_lexicon['negative']['words']:
            return {
                'category': 'negative',
                'base_score': -0.7,
                'found': True
            }
        
        # Check neutral words
        if word in self.sentiment_lexicon['neutral']['words']:
            return {
                'category': 'neutral',
                'base_score': 0.0,
                'found': True
            }
        
        # Unknown word - neutral
        return {
            'category': 'neutral',
            'base_score': 0.0,
            'found': False
        }
    
    def _score_to_label(self, score: float) -> str:
        """Convert numerical score to sentiment label"""
        if score > 0.3:
            return 'positive'
        elif score < -0.3:
            return 'negative'
        else:
            return 'neutral'
    
    def _calculate_confidence(self, score: float, details: Dict[str, Any]) -> float:
        """Calculate confidence level for sentiment analysis"""
        # Base confidence from score magnitude
        base_confidence = min(abs(score), 1.0)
        
        # Adjust based on number of sentiment words found
        sentiment_words = len(details['positive_words']) + len(details['negative_words'])
        total_words = details['total_words']
        
        if total_words > 0:
            sentiment_ratio = sentiment_words / total_words
            confidence = base_confidence * (0.5 + sentiment_ratio * 0.5)
        else:
            confidence = 0.0
        
        return min(1.0, max(0.0, confidence))
    
    def _get_text_stats(self, text: str) -> Dict[str, Any]:
        """Get basic text statistics"""
        return {
            'character_count': len(text),
            'word_count': len(text.split()),
            'sentence_count': len(re.split(r'[.!?]+', text)) - 1,
            'has_exclamation': '!' in text,
            'has_question': '?' in text,
            'has_caps': any(c.isupper() for c in text),
            'all_caps_ratio': sum(1 for c in text if c.isupper()) / len(text) if text else 0
        }
    
    def get_sentiment_stats(self) -> Dict[str, Any]:
        """Get sentiment analysis statistics"""
        if not self.analysis_history:
            return {'total_analyses': 0}
        
        total = len(self.analysis_history)
        
        # Count by sentiment
        sentiment_counts = {'positive': 0, 'negative': 0, 'neutral': 0}
        for analysis in self.analysis_history:
            sentiment = analysis['sentiment_label']
            if sentiment in sentiment_counts:
                sentiment_counts[sentiment] += 1
        
        # Calculate averages
        avg_score = sum(a['sentiment_score'] for a in self.analysis_history) / total
        
        return {
            'total_analyses': total,
            'sentiment_distribution': sentiment_counts,
            'average_score': avg_score,
            'recent_analyses': self.analysis_history[-5:]
        }
    
    def add_custom_words(self, sentiment_category: str, words: List[str]):
        """Add custom words to sentiment lexicon"""
        if sentiment_category in self.sentiment_lexicon:
            existing_words = self.sentiment_lexicon[sentiment_category]['words']
            new_words = [word for word in words if word not in existing_words]
            existing_words.extend(new_words)
            logger.info(f"Added {len(new_words)} custom {sentiment_category} words")
    
    def remove_words(self, sentiment_category: str, words: List[str]):
        """Remove words from sentiment lexicon"""
        if sentiment_category in self.sentiment_lexicon:
            existing_words = self.sentiment_lexicon[sentiment_category]['words']
            for word in words:
                if word in existing_words:
                    existing_words.remove(word)
            logger.info(f"Removed words from {sentiment_category} category")
