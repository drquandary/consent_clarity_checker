"""
Pytest configuration for Consent Clarity Checker testing.

Includes medical-specific fixtures and configuration.
"""

import pytest
import sys
from pathlib import Path
from unittest.mock import Mock, patch

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import shared fixtures
from shared_testing_utils.fixtures import *
from shared_testing_utils.mock_data import MockDataGenerator

# Medical application specific fixtures

@pytest.fixture
def consent_app():
    """Create consent clarity checker application instance."""
    from app.main import app
    return app

@pytest.fixture
def consent_client(consent_app):
    """Create test client for consent app."""
    from fastapi.testclient import TestClient
    return TestClient(consent_app)

@pytest.fixture
def sample_consent_text():
    """Generate sample consent form text."""
    return """
    You are being invited to take part in a research study. Before you decide 
    whether to participate, it is important for you to understand why the research 
    is being done and what it will involve.

    The purpose of this study is to investigate brain changes in aging and dementia. 
    This study involves brain imaging using magnetic resonance imaging (MRI) and 
    cognitive testing. The procedures in this study are considered research and 
    are not part of your regular medical care.

    The total time commitment is approximately 3-4 hours over 2 visits. During the
    first visit, you will complete cognitive tests and questionnaires. During the
    second visit, you will have an MRI scan of your brain.

    Risks of participating include minimal discomfort during the MRI scan and
    potential anxiety from test performance. There are no known long-term risks.

    Benefits may include early detection of cognitive changes and contribution to
    scientific knowledge that may help others in the future.

    Your participation is voluntary and you may withdraw at any time without penalty.
    All information will be kept confidential according to institutional policies.
    """

@pytest.fixture
def complex_medical_text():
    """Generate complex medical consent text."""
    return """
    The experimental procedure will utilize sophisticated neuroimaging techniques to facilitate 
    comprehensive investigation of cerebral hemodynamics during cognitive task performance. 
    Participants will be required to provide informed consent prior to commencement of the 
    research protocol, which may involve potential adverse events including claustrophobia 
    and discomfort during magnetic resonance imaging acquisition sequences. The investigator 
    will utilize confidentiality measures and facilitate voluntary withdrawal procedures.
    """

@pytest.fixture
def simple_consent_text():
    """Generate simple, readable consent text."""
    return """
    We want to ask you to join our research study. Before you decide, 
    we want you to know what the study is about and what you will do.

    We are studying how the brain changes as people get older. You will 
    take some tests and have a brain scan. This is for research only, 
    not for your regular doctor visits.

    You will spend about 3-4 hours with us over 2 visits. First, you 
    will take some tests. Then you will have a brain scan.

    The risks are small. You might feel nervous about the tests or 
    uncomfortable during the brain scan. We don't think there are 
    any long-term risks.

    This might help you learn about your thinking skills early. It 
    will also help us learn how to help other people in the future.

    You don't have to join this study. You can quit at any time. 
    We will keep all your information private.
    """

@pytest.fixture
def mock_textstat():
    """Mock textstat library for testing."""
    with patch('app.routes.textstat') as mock_textstat:
        # Configure mock methods
        mock_textstat.flesch_kincaid_grade.return_value = 12.5
        mock_textstat.flesch_reading_ease.return_value = 45.2
        mock_textstat.smog_index.return_value = 13.1
        mock_textstat.coleman_liau_index.return_value = 11.8
        mock_textstat.automated_readability_index.return_value = 12.3
        mock_textstat.dale_chall_readability_score.return_value = 8.7
        mock_textstat.gunning_fog.return_value = 13.5
        mock_textstat.lexicon_count.return_value = 25
        mock_textstat.sentence_count.return_value = 2
        mock_textstat.syllable_count.return_value = 45
        mock_textstat.difficult_words.return_value = 8
        
        yield mock_textstat

@pytest.fixture
def readability_test_cases():
    """Generate test cases for readability analysis."""
    return [
        {
            'text': 'This is very simple text. It has short words.',
            'expected_grade_level': 'low',  # < 8
            'description': 'Simple text'
        },
        {
            'text': 'The participant must understand the informed consent procedure before initiating the research protocol.',
            'expected_grade_level': 'medium',  # 8-12
            'description': 'Medium complexity'
        },
        {
            'text': 'The utilization of sophisticated methodological approaches necessitates comprehensive evaluation of multifaceted neuropsychological parameters.',
            'expected_grade_level': 'high',  # > 12
            'description': 'Complex academic text'
        }
    ]

@pytest.fixture
def rewrite_test_cases():
    """Generate test cases for text rewriting."""
    return [
        {
            'original': 'The participant must provide informed consent.',
            'expected_changes': ['participant', 'informed consent'],
            'expected_replacements': ['you', 'permission form']
        },
        {
            'original': 'Adverse events may occur during the procedure.',
            'expected_changes': ['adverse events', 'procedure'],
            'expected_replacements': ['harmful effects', 'process']
        },
        {
            'original': 'The investigator will maintain confidentiality.',
            'expected_changes': ['investigator', 'confidentiality'],
            'expected_replacements': ['researcher', 'privacy']
        }
    ]

@pytest.fixture
def diff_test_cases():
    """Generate test cases for diff generation."""
    return [
        {
            'original': 'The participant must read the consent form.',
            'revised': 'You must read the permission form.',
            'expected_changes': True,
            'description': 'Basic word replacement'
        },
        {
            'original': 'Line 1\nLine 2\nLine 3',
            'revised': 'Line 1\nModified Line 2\nLine 3\nLine 4',
            'expected_changes': True,
            'description': 'Multiline text changes'
        },
        {
            'original': 'Identical text.',
            'revised': 'Identical text.',
            'expected_changes': False,
            'description': 'No changes'
        }
    ]

# Markers for consent clarity checker tests
pytest.mark.consent = pytest.mark.mark('consent')
pytest.mark.readability = pytest.mark.mark('readability')
pytest.mark.rewriting = pytest.mark.mark('rewriting')
pytest.mark.diff = pytest.mark.mark('diff')
pytest.mark.integration = pytest.mark.mark('integration')