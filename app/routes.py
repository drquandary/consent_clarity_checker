from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from pathlib import Path
import csv
import difflib
import re
from typing import Optional, Tuple, List, Dict
try:
    import textstat
except ImportError:
    textstat = None

router = APIRouter()


class SampleRequest(BaseModel):
    sample_id: int
    value: float


class ReadabilityRequest(BaseModel):
    text: str


class RewriteRequest(BaseModel):
    text: str
    target_grade_level: int = 8


class DiffRequest(BaseModel):
    original_text: str
    revised_text: str


def _data_csv_path() -> Path:
    return Path(__file__).resolve().parents[1] / 'data' / 'sample_data.csv'


def _lookup_csv(sample_id: int) -> Tuple[Optional[float], int, Optional[float]]:
    csv_file = _data_csv_path()
    if not csv_file.exists():
        return None, 0, None
    total = 0.0
    count = 0
    found_value: Optional[float] = None
    with csv_file.open('r', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                sid = int(row.get('sample_id', ''))
                val = float(row.get('value', ''))
            except (TypeError, ValueError):
                continue
            count += 1
            total += val
            if sid == sample_id:
                found_value = val
    mean = (total / count) if count else None
    return found_value, count, mean


@router.get('/health')
async def health():
    return {'status': 'ok'}


@router.post('/process')
async def process_data(request: SampleRequest):
    result = request.value * 2
    csv_value, rows, mean = _lookup_csv(request.sample_id)
    response = {
        'sample_id': request.sample_id,
        'result': result,
    }
    if csv_value is not None:
        response['csv_value'] = csv_value
    response['dataset_rows'] = rows
    if mean is not None:
        response['dataset_mean'] = mean
    return response


@router.post('/readability')
async def analyze_readability(request: ReadabilityRequest):
    """Analyze consent form readability using multiple metrics."""
    if not textstat:
        raise HTTPException(status_code=500, detail="textstat library not available")
    
    text = request.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    # Calculate multiple readability metrics
    metrics = {
        'flesch_kincaid_grade': textstat.flesch_kincaid_grade(text),
        'flesch_reading_ease': textstat.flesch_reading_ease(text),
        'smog_index': textstat.smog_index(text),
        'coleman_liau_index': textstat.coleman_liau_index(text),
        'automated_readability_index': textstat.automated_readability_index(text),
        'dale_chall_readability_score': textstat.dale_chall_readability_score(text),
        'gunning_fog': textstat.gunning_fog(text),
        'average_grade_level': 0.0
    }
    
    # Calculate average grade level
    grade_metrics = [
        metrics['flesch_kincaid_grade'],
        metrics['smog_index'],
        metrics['coleman_liau_index'], 
        metrics['automated_readability_index'],
        metrics['gunning_fog']
    ]
    metrics['average_grade_level'] = sum(grade_metrics) / len(grade_metrics)
    
    # Generate suggestions based on grade level
    suggestions = _generate_readability_suggestions(metrics['average_grade_level'], text)
    
    return {
        'metrics': metrics,
        'grade_level': round(metrics['average_grade_level'], 1),
        'suggestions': suggestions,
        'text_stats': {
            'character_count': len(text),
            'word_count': textstat.lexicon_count(text),
            'sentence_count': textstat.sentence_count(text),
            'syllable_count': textstat.syllable_count(text)
        }
    }


@router.post('/rewrite')
async def rewrite_consent(request: RewriteRequest):
    """Provide rule-based suggestions for simplifying consent text."""
    text = request.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    # Apply rule-based simplification
    rewritten_text = _apply_simplification_rules(text)
    
    # Generate suggestions
    suggestions = _get_rewrite_suggestions(text, rewritten_text)
    
    return {
        'original_text': text,
        'rewritten_text': rewritten_text,
        'suggestions': suggestions,
        'changes_made': len(suggestions)
    }


@router.post('/diff')
async def generate_diff(request: DiffRequest):
    """Generate unified diff between original and revised consent text."""
    original_lines = request.original_text.splitlines(keepends=True)
    revised_lines = request.revised_text.splitlines(keepends=True)
    
    # Generate unified diff
    diff = list(difflib.unified_diff(
        original_lines,
        revised_lines,
        fromfile='original_consent.txt',
        tofile='revised_consent.txt',
        lineterm=''
    ))
    
    # Count changes
    additions = len([line for line in diff if line.startswith('+') and not line.startswith('+++')])
    deletions = len([line for line in diff if line.startswith('-') and not line.startswith('---')])
    
    return {
        'diff': ''.join(diff),
        'additions': additions,
        'deletions': deletions,
        'total_changes': additions + deletions
    }


def _generate_readability_suggestions(grade_level: float, text: str) -> List[str]:
    """Generate readability improvement suggestions."""
    suggestions = []
    
    if grade_level > 12:
        suggestions.append("Text is at college level - consider significant simplification")
    elif grade_level > 8:
        suggestions.append("Text exceeds recommended 8th grade reading level")
    else:
        suggestions.append("Text meets recommended readability guidelines")
    
    # Check for common issues
    if textstat and textstat.lexicon_count(text) / textstat.sentence_count(text) > 20:
        suggestions.append("Consider breaking long sentences (avg >20 words) into shorter ones")
    
    # Check for complex words
    if textstat:
        complex_word_ratio = textstat.difficult_words(text) / textstat.lexicon_count(text) if textstat.lexicon_count(text) > 0 else 0
        if complex_word_ratio > 0.15:
            suggestions.append("High percentage of difficult words - consider simpler alternatives")
    
    # Check for passive voice indicators
    passive_indicators = len(re.findall(r'\b(is|are|was|were|be|been|being)\s+\w+ed\b', text, re.IGNORECASE))
    if passive_indicators > 3:
        suggestions.append("Consider converting passive voice to active voice")
    
    return suggestions


def _apply_simplification_rules(text: str) -> str:
    """Apply rule-based text simplification."""
    # Dictionary of complex -> simple replacements
    simplifications = {
        r'\binformed consent\b': 'permission form',
        r'\bparticipant\b': 'you',
        r'\binvestigator\b': 'researcher', 
        r'\bprocedure\b': 'process',
        r'\badverse event\b': 'harmful effect',
        r'\bconfidentiality\b': 'privacy',
        r'\bvoluntary\b': 'your choice',
        r'\bwithdraw\b': 'quit',
        r'\bterminate\b': 'end',
        r'\binitiate\b': 'start',
        r'\butilize\b': 'use',
        r'\bfacilitate\b': 'help',
        r'\bdemonstrate\b': 'show'
    }
    
    result = text
    for pattern, replacement in simplifications.items():
        result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
    
    return result


def _get_rewrite_suggestions(original: str, rewritten: str) -> List[str]:
    """Generate list of specific changes made."""
    suggestions = []
    
    # Simple word replacement tracking
    if 'informed consent' in original.lower() and 'permission form' in rewritten.lower():
        suggestions.append("Replaced 'informed consent' with 'permission form'")
    if 'participant' in original.lower() and 'you' in rewritten.lower():
        suggestions.append("Replaced 'participant' with 'you' for direct address")
    if 'adverse event' in original.lower() and 'harmful effect' in rewritten.lower():
        suggestions.append("Replaced 'adverse event' with 'harmful effect'")
    if 'procedure' in original.lower() and 'process' in rewritten.lower():
        suggestions.append("Replaced 'procedure' with 'process'")
    if 'confidentiality' in original.lower() and 'privacy' in rewritten.lower():
        suggestions.append("Replaced 'confidentiality' with 'privacy'")
    
    return suggestions