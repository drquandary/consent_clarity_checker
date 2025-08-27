"""Plain language rewriting engine for consent forms."""

from typing import Dict, List, Any, Optional
import re
from .common_utils.error_handling import handle_errors, ProcessingError
from .common_utils.logging_config import get_logger

logger = get_logger(__name__)


class PlainLanguageRewriter:
    """Engine for rewriting consent forms in plain language."""

    def __init__(self):
        """Initialize the plain language rewriter."""
        self.term_replacements = self._load_term_replacements()
        self.complexity_patterns = self._load_complexity_patterns()

    def _load_term_replacements(self) -> Dict[str, str]:
        """Load medical and legal terms with plain language alternatives."""
        return {
            # Medical terms
            "neuroimaging": "brain imaging",
            "functional magnetic resonance imaging": "brain activity scan",
            "electroencephalography": "brain wave recording",
            "transcranial magnetic stimulation": "brain stimulation",
            "positron emission tomography": "metabolic brain scan",
            "magnetoencephalography": "magnetic brain wave recording",

            # Legal terms
            "hereinafter": "from now on",
            "whereas": "because",
            "notwithstanding": "despite",
            "hereby": "by this",
            "thereof": "of it",
            "thereto": "to it",

            # Research terms
            "informed consent": "permission after being informed",
            "principal investigator": "lead researcher",
            "adverse event": "unwanted side effect",
            "protocol": "study plan",
            "participant": "person taking part",
            "voluntary": "optional",
            "confidentiality": "privacy",
            "anonymized": "made anonymous"
        }

    def _load_complexity_patterns(self) -> List[Dict[str, Any]]:
        """Load patterns for simplifying complex sentence structures."""
        return [
            {
                'pattern': r'(\w+) shall (\w+)',
                'replacement': r'\1 will \2',
                'description': 'Replace shall with will'
            },
            {
                'pattern': r'(\w+) will not (\w+)',
                'replacement': r'\1 won\'t \2',
                'description': 'Contract will not to won\'t'
            },
            {
                'pattern': r'(\w+) cannot (\w+)',
                'replacement': r'\1 can\'t \2',
                'description': 'Contract cannot to can\'t'
            },
            {
                'pattern': r'in the event that',
                'replacement': r'if',
                'description': 'Simplify conditional phrases'
            },
            {
                'pattern': r'prior to',
                'replacement': r'before',
                'description': 'Simplify preposition phrases'
            },
            {
                'pattern': r'subsequent to',
                'replacement': r'after',
                'description': 'Simplify preposition phrases'
            },
            {
                'pattern': r'with respect to',
                'replacement': r'about',
                'description': 'Simplify preposition phrases'
            },
            {
                'pattern': r'it is (\w+) that',
                'replacement': r'',
                'description': 'Remove expletive constructions'
            }
        ]

    @handle_errors
    def rewrite_text(self, text: str, aggressive: bool = False) -> Dict[str, Any]:
        """
        Rewrite text in plain language.

        Args:
            text: Original text to rewrite
            aggressive: If True, apply more aggressive simplifications

        Returns:
            Dictionary with rewritten text and change summary

        Raises:
            ProcessingError: If rewriting fails
        """
        if not text or not text.strip():
            raise ProcessingError("No text provided for rewriting")

        original_text = text
        rewritten_text = text

        changes = []

        # Apply term replacements
        for term, replacement in self.term_replacements.items():
            pattern = r'\b' + re.escape(term) + r'\b'
            if re.search(pattern, rewritten_text, re.IGNORECASE):
                rewritten_text = re.sub(pattern, replacement, rewritten_text, flags=re.IGNORECASE)
                changes.append({
                    'type': 'term_replacement',
                    'original': term,
                    'replacement': replacement
                })

        # Apply complexity pattern simplifications
        for pattern_info in self.complexity_patterns:
            pattern = pattern_info['pattern']
            replacement = pattern_info['replacement']

            if re.search(pattern, rewritten_text, re.IGNORECASE):
                original_count = len(re.findall(pattern, rewritten_text, re.IGNORECASE))
                rewritten_text = re.sub(pattern, replacement, rewritten_text, flags=re.IGNORECASE)
                new_count = len(re.findall(pattern, rewritten_text, re.IGNORECASE))

                if original_count > new_count:
                    changes.append({
                        'type': 'pattern_simplification',
                        'pattern': pattern,
                        'replacement': replacement,
                        'description': pattern_info['description'],
                        'occurrences': original_count - new_count
                    })

        if aggressive:
            rewritten_text = self._apply_aggressive_simplifications(rewritten_text, changes)

        return {
            'original_text': original_text,
            'rewritten_text': rewritten_text,
            'changes': changes,
            'change_count': len(changes),
            'aggressive_mode': aggressive
        }

    def _apply_aggressive_simplifications(self, text: str, changes: List[Dict]) -> str:
        """Apply more aggressive simplifications."""
        # Additional aggressive patterns
        aggressive_patterns = [
            (r'(\w+),\s*which\s+(\w+)', r'\1 that \2'),
            (r'(\w+)\s+and/or\s+(\w+)', r'\1 or \2'),
            (r'(\w+)\s+is defined as\s+(\w+)', r'\1 means \2'),
            (r'(\w+)\s+shall have the right to\s+(\w+)', r'\1 can \2'),
            (r'(\w+)\s+is required to\s+(\w+)', r'\1 must \2'),
        ]

        for pattern, replacement in aggressive_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                original_count = len(re.findall(pattern, text, re.IGNORECASE))
                text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
                new_count = len(re.findall(pattern, text, re.IGNORECASE))

                if original_count > new_count:
                    changes.append({
                        'type': 'aggressive_simplification',
                        'pattern': pattern,
                        'replacement': replacement,
                        'occurrences': original_count - new_count
                    })

        return text

    def get_suggestions(self, text: str) -> List[str]:
        """
        Get suggestions for improving text clarity.

        Args:
            text: Text to analyze

        Returns:
            List of suggestions
        """
        suggestions = []

        # Check for long sentences
        sentences = re.split(r'[.!?]+', text)
        long_sentences = [s for s in sentences if len(s.split()) > 30]
        if long_sentences:
            suggestions.append(f"Break up {len(long_sentences)} long sentences (>30 words)")

        # Check for complex words
        words = re.findall(r'\b\w+\b', text.lower())
        complex_words = [w for w in words if len(w) > 8]
        if len(complex_words) > len(words) * 0.1:  # More than 10% complex words
            suggestions.append("Consider replacing some long words with shorter alternatives")

        # Check for passive voice
        passive_indicators = [' is ', ' are ', ' was ', ' were ', ' be ', ' been ', ' being ']
        passive_count = sum(text.lower().count(indicator) for indicator in passive_indicators)
        if passive_count > len(sentences) * 0.5:
            suggestions.append("Consider using active voice in some sentences")

        # Check for medical/legal jargon
        jargon_terms = ['hereinafter', 'notwithstanding', 'whereas', 'protocol', 'participant']
        found_jargon = [term for term in jargon_terms if term in text.lower()]
        if found_jargon:
            suggestions.append(f"Consider explaining or replacing jargon terms: {', '.join(found_jargon)}")

        return suggestions

    def calculate_improvement_score(self, original_analysis: Dict, rewritten_analysis: Dict) -> Dict[str, Any]:
        """
        Calculate improvement score between original and rewritten text.

        Args:
            original_analysis: Readability analysis of original text
            rewritten_analysis: Readability analysis of rewritten text

        Returns:
            Improvement score and details
        """
        if ('summary' not in original_analysis or 'summary' not in rewritten_analysis or
            'average_grade_level' not in original_analysis['summary'] or
            'average_grade_level' not in rewritten_analysis['summary']):
            return {'error': 'Insufficient analysis data for comparison'}

        orig_score = original_analysis['summary']['average_grade_level']
        rewritten_score = rewritten_analysis['summary']['average_grade_level']

        improvement = orig_score - rewritten_score
        percentage_improvement = (improvement / orig_score) * 100 if orig_score > 0 else 0

        return {
            'original_score': orig_score,
            'rewritten_score': rewritten_score,
            'improvement': round(improvement, 2),
            'percentage_improvement': round(percentage_improvement, 2),
            'improved': improvement > 0,
            'significant_improvement': improvement > 1.0  # More than 1 grade level improvement
        }