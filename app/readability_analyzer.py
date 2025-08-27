"""Advanced readability analysis for consent forms."""

from typing import Dict, List, Any, Optional
import textstat
from .common_utils.error_handling import handle_errors, ProcessingError
from .common_utils.logging_config import get_logger

logger = get_logger(__name__)


class ReadabilityAnalyzer:
    """Comprehensive readability analysis for consent forms."""

    def __init__(self):
        """Initialize the readability analyzer."""
        self.metrics = {
            'flesch_kincaid_grade': {
                'name': 'Flesch-Kincaid Grade Level',
                'description': 'Grade level required to understand the text',
                'range': '0-20+ (lower is easier)',
                'method': textstat.flesch_kincaid_grade
            },
            'flesch_reading_ease': {
                'name': 'Flesch Reading Ease',
                'description': 'Ease of reading (higher is easier)',
                'range': '0-100',
                'method': textstat.flesch_reading_ease
            },
            'smog_index': {
                'name': 'SMOG Index',
                'description': 'Grade level based on complex words',
                'range': '0-20+',
                'method': textstat.smog_index
            },
            'dale_chall_readability_score': {
                'name': 'Dale-Chall Readability Score',
                'description': 'Grade level based on familiar words',
                'range': '0-10+',
                'method': textstat.dale_chall_readability_score
            },
            'gunning_fog': {
                'name': 'Gunning Fog Index',
                'description': 'Grade level based on complex sentences',
                'range': '0-20+',
                'method': textstat.gunning_fog
            },
            'automated_readability_index': {
                'name': 'Automated Readability Index',
                'description': 'Grade level based on characters per word',
                'range': '0-20+',
                'method': textstat.automated_readability_index
            },
            'coleman_liau_index': {
                'name': 'Coleman-Liau Index',
                'description': 'Grade level based on letter count',
                'range': '0-20+',
                'method': textstat.coleman_liau_index
            },
            'linsear_write_formula': {
                'name': 'Linsear Write Formula',
                'description': 'Grade level for technical writing',
                'range': '0-20+',
                'method': textstat.linsear_write_formula
            }
        }

    @handle_errors
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Perform comprehensive readability analysis on text.

        Args:
            text: The text to analyze

        Returns:
            Dictionary containing all readability metrics and summary

        Raises:
            ProcessingError: If analysis fails
        """
        if not text or not text.strip():
            raise ProcessingError("No text provided for analysis")

        results = {}

        # Calculate all readability metrics
        for metric_key, metric_info in self.metrics.items():
            try:
                score = metric_info['method'](text)
                results[metric_key] = {
                    'score': score,
                    'name': metric_info['name'],
                    'description': metric_info['description'],
                    'range': metric_info['range']
                }
            except Exception as e:
                logger.warning(f"Failed to calculate {metric_key}: {e}")
                results[metric_key] = {
                    'score': None,
                    'name': metric_info['name'],
                    'description': metric_info['description'],
                    'range': metric_info['range'],
                    'error': str(e)
                }

        # Calculate summary statistics
        valid_scores = [
            result['score'] for result in results.values()
            if result['score'] is not None and isinstance(result['score'], (int, float))
        ]

        summary = {}
        if valid_scores:
            summary = {
                'average_grade_level': round(sum(valid_scores) / len(valid_scores), 2),
                'min_grade_level': min(valid_scores),
                'max_grade_level': max(valid_scores),
                'grade_level_range': round(max(valid_scores) - min(valid_scores), 2),
                'metrics_calculated': len(valid_scores),
                'total_metrics': len(self.metrics)
            }

            # Overall assessment
            avg_level = summary['average_grade_level']
            if avg_level <= 6:
                summary['overall_assessment'] = 'Very Easy'
                summary['recommendation'] = 'Text is accessible to most readers'
            elif avg_level <= 8:
                summary['overall_assessment'] = 'Easy'
                summary['recommendation'] = 'Text is generally accessible'
            elif avg_level <= 12:
                summary['overall_assessment'] = 'Standard'
                summary['recommendation'] = 'Text may be challenging for some readers'
            elif avg_level <= 16:
                summary['overall_assessment'] = 'Difficult'
                summary['recommendation'] = 'Consider simplifying for better accessibility'
            else:
                summary['overall_assessment'] = 'Very Difficult'
                summary['recommendation'] = 'Significant simplification recommended'
        else:
            summary = {
                'error': 'No valid readability scores could be calculated'
            }

        return {
            'metrics': results,
            'summary': summary,
            'text_stats': self._calculate_text_stats(text)
        }

    def _calculate_text_stats(self, text: str) -> Dict[str, Any]:
        """Calculate basic text statistics."""
        sentences = textstat.sentence_count(text)
        words = textstat.lexicon_count(text)
        syllables = textstat.syllable_count(text)
        characters = len(text)

        return {
            'sentences': sentences,
            'words': words,
            'syllables': syllables,
            'characters': characters,
            'avg_words_per_sentence': round(words / max(sentences, 1), 2),
            'avg_syllables_per_word': round(syllables / max(words, 1), 2),
            'avg_characters_per_word': round(characters / max(words, 1), 2)
        }

    def compare_texts(self, original_text: str, rewritten_text: str) -> Dict[str, Any]:
        """
        Compare readability of original and rewritten texts.

        Args:
            original_text: Original consent form text
            rewritten_text: Rewritten version

        Returns:
            Comparison results
        """
        original_analysis = self.analyze_text(original_text)
        rewritten_analysis = self.analyze_text(rewritten_text)

        comparison = {
            'original': original_analysis,
            'rewritten': rewritten_analysis,
            'improvements': {}
        }

        # Calculate improvements
        if (original_analysis['summary'].get('average_grade_level') and
            rewritten_analysis['summary'].get('average_grade_level')):

            orig_avg = original_analysis['summary']['average_grade_level']
            rewritten_avg = rewritten_analysis['summary']['average_grade_level']

            comparison['improvements']['grade_level_change'] = round(orig_avg - rewritten_avg, 2)
            comparison['improvements']['improvement'] = orig_avg > rewritten_avg

            if orig_avg > rewritten_avg:
                improvement_amount = orig_avg - rewritten_avg
                comparison['improvements']['description'] = f"Grade level improved by {improvement_amount:.1f} levels"
            else:
                worsening_amount = rewritten_avg - orig_avg
                comparison['improvements']['description'] = f"Grade level increased by {worsening_amount:.1f} levels"

        return comparison

    def get_recommendations(self, analysis_result: Dict[str, Any]) -> List[str]:
        """
        Generate specific recommendations based on analysis results.

        Args:
            analysis_result: Result from analyze_text method

        Returns:
            List of recommendations
        """
        recommendations = []
        summary = analysis_result.get('summary', {})

        if 'average_grade_level' not in summary:
            return ["Unable to generate recommendations due to analysis errors"]

        avg_level = summary['average_grade_level']

        if avg_level > 12:
            recommendations.append("Use shorter sentences and simpler words")
            recommendations.append("Break down complex medical terms with explanations")
            recommendations.append("Use active voice instead of passive voice")
            recommendations.append("Replace technical jargon with plain language alternatives")

        if avg_level > 10:
            recommendations.append("Explain acronyms and abbreviations on first use")
            recommendations.append("Use bullet points or numbered lists for complex information")
            recommendations.append("Add examples or analogies for abstract concepts")

        if avg_level > 8:
            recommendations.append("Use shorter paragraphs")
            recommendations.append("Highlight key information with bold or italics")
            recommendations.append("Use white space effectively to improve readability")

        # Text statistics recommendations
        text_stats = analysis_result.get('text_stats', {})
        if text_stats.get('avg_words_per_sentence', 0) > 25:
            recommendations.append("Break up long sentences into shorter ones")

        if text_stats.get('avg_syllables_per_word', 0) > 2:
            recommendations.append("Replace complex words with simpler alternatives")

        return recommendations