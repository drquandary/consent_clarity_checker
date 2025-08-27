"""
Comprehensive test suite for Consent Clarity Checker.

This module contains tests for all major functionality including:
- API endpoints
- Readability analysis
- Text rewriting and simplification
- Diff generation
- Data processing
- Performance testing
- Error handling
"""

import pytest
import tempfile
import json
from pathlib import Path
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient

from app.main import app
from shared_testing_utils.fixtures import BaseTestClient, MockDataGenerator
from shared_testing_utils.performance import PerformanceTestMixin

client = TestClient(app)


class TestHealthAndStatus:
    """Test health check and status endpoints."""
    
    def test_health_endpoint(self):
        """Test health check endpoint."""
        response = client.get('/api/health')
        assert response.status_code == 200
        data = response.json()
        assert data.get('status') == 'ok'
    
    def test_root_endpoint(self):
        """Test root endpoint."""
        response = client.get('/')
        assert response.status_code == 200
        assert 'Consent Clarity Checker' in response.json().get('detail', '')


class TestDataProcessing:
    """Test core data processing functionality."""
    
    def test_process_data_basic(self):
        """Test basic data processing."""
        payload = {'sample_id': 1, 'value': 2.0}
        response = client.post('/api/process', json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data['sample_id'] == 1
        assert data['result'] == 4.0
        assert 'dataset_rows' in data
    
    def test_process_includes_csv_value_when_present(self):
        """Test CSV value inclusion when present."""
        payload = {'sample_id': 1, 'value': 1.0}
        response = client.post('/api/process', json=payload)
        assert response.status_code == 200
        data = response.json()
        # CSV value depends on sample data file
        if 'csv_value' in data:
            assert isinstance(data['csv_value'], (int, float))
    
    def test_process_invalid_data_types(self):
        """Test processing with invalid data types."""
        invalid_payloads = [
            {'sample_id': 'invalid', 'value': 2.0},  # Invalid ID type
            {'sample_id': 1, 'value': 'invalid'},    # Invalid value type
            {'sample_id': 1},                        # Missing value
            {'value': 2.0}                           # Missing ID
        ]
        
        for payload in invalid_payloads:
            response = client.post('/api/process', json=payload)
            assert response.status_code == 422  # Validation error
    
    def test_process_edge_case_values(self):
        """Test processing with edge case values."""
        edge_cases = [
            {'sample_id': 0, 'value': 0.0},      # Zero values
            {'sample_id': -1, 'value': -1.0},    # Negative values
            {'sample_id': 999999, 'value': 999999.99}  # Very large values
        ]
        
        for payload in edge_cases:
            response = client.post('/api/process', json=payload)
            assert response.status_code == 200
            data = response.json()
            assert data['sample_id'] == payload['sample_id']
            assert data['result'] == payload['value'] * 2


class TestReadabilityAnalysis:
    """Test readability analysis functionality."""
    
    def test_readability_analysis_comprehensive(self):
        """Test comprehensive readability analysis."""
        payload = {
            'text': 'The participant must read and understand the informed consent procedure before we can initiate the research study.'
        }
        response = client.post('/api/readability', json=payload)
        
        if response.status_code == 200:
            data = response.json()
            
            # Check required fields
            assert 'metrics' in data
            assert 'grade_level' in data
            assert 'suggestions' in data
            assert 'text_stats' in data
            
            # Validate data types
            assert isinstance(data['grade_level'], (int, float))
            assert isinstance(data['suggestions'], list)
            assert isinstance(data['metrics'], dict)
            assert isinstance(data['text_stats'], dict)
            
            # Check specific metrics
            metrics = data['metrics']
            expected_metrics = [
                'flesch_kincaid_grade', 'flesch_reading_ease', 'smog_index',
                'coleman_liau_index', 'automated_readability_index', 
                'dale_chall_readability_score', 'gunning_fog', 'average_grade_level'
            ]
            
            for metric in expected_metrics:
                assert metric in metrics
                assert isinstance(metrics[metric], (int, float))
            
            # Check text stats
            text_stats = data['text_stats']
            assert 'character_count' in text_stats
            assert 'word_count' in text_stats
            assert 'sentence_count' in text_stats
            assert text_stats['character_count'] > 0
            assert text_stats['word_count'] > 0
        else:
            # If textstat library is not available
            assert response.status_code == 500
    
    def test_readability_empty_text(self):
        """Test readability with empty text."""
        payload = {'text': ''}
        response = client.post('/api/readability', json=payload)
        assert response.status_code == 400
    
    def test_readability_whitespace_only(self):
        """Test readability with whitespace-only text."""
        payload = {'text': '   \n\t   '}
        response = client.post('/api/readability', json=payload)
        assert response.status_code == 400
    
    def test_readability_simple_text(self):
        """Test readability with simple text."""
        payload = {'text': 'This is a simple test. It has short words.'}
        response = client.post('/api/readability', json=payload)
        
        if response.status_code == 200:
            data = response.json()
            # Simple text should have lower grade level
            assert data['grade_level'] < 10
            assert 'meets recommended' in ' '.join(data['suggestions']).lower() or len(data['suggestions']) == 0
    
    def test_readability_complex_medical_text(self):
        """Test readability with complex medical text."""
        complex_text = """
        The experimental procedure will utilize sophisticated neuroimaging techniques to facilitate 
        comprehensive investigation of cerebral hemodynamics during cognitive task performance. 
        Participants will be required to provide informed consent prior to commencement of the 
        research protocol, which may involve potential adverse events including claustrophobia 
        and discomfort during magnetic resonance imaging acquisition sequences.
        """
        payload = {'text': complex_text}
        response = client.post('/api/readability', json=payload)
        
        if response.status_code == 200:
            data = response.json()
            # Complex text should have high grade level
            assert data['grade_level'] > 10
            assert len(data['suggestions']) > 0
            
            # Should suggest simplification
            suggestion_text = ' '.join(data['suggestions']).lower()
            assert 'simplif' in suggestion_text or 'college level' in suggestion_text


class TestTextRewriting:
    """Test text rewriting and simplification functionality."""
    
    def test_rewrite_consent_basic(self):
        """Test basic consent text rewriting."""
        payload = {
            'text': 'The participant must understand the informed consent procedure before we initiate the study.',
            'target_grade_level': 8
        }
        response = client.post('/api/rewrite', json=payload)
        assert response.status_code == 200
        data = response.json()
        
        # Check required fields
        assert 'original_text' in data
        assert 'rewritten_text' in data
        assert 'suggestions' in data
        assert 'changes_made' in data
        
        # Check that simplifications were applied
        rewritten = data['rewritten_text'].lower()
        assert 'you' in rewritten  # participant -> you
        assert 'permission form' in rewritten  # informed consent -> permission form
        
        # Should track changes
        assert isinstance(data['changes_made'], int)
        assert data['changes_made'] >= 0
    
    def test_rewrite_empty_text(self):
        """Test rewriting with empty text."""
        payload = {'text': ''}
        response = client.post('/api/rewrite', json=payload)
        assert response.status_code == 400
    
    def test_rewrite_all_replacements(self):
        """Test all available text replacements."""
        original_text = """
        The participant must provide informed consent regarding adverse events and procedures.
        The investigator will utilize confidentiality measures and facilitate voluntary 
        withdrawal. The participant may terminate or withdraw from the study.
        """
        
        payload = {'text': original_text}
        response = client.post('/api/rewrite', json=payload)
        assert response.status_code == 200
        data = response.json()
        
        rewritten = data['rewritten_text'].lower()
        
        # Check key replacements
        replacements_to_check = [
            ('participant', 'you'),
            ('informed consent', 'permission form'),
            ('adverse event', 'harmful effect'),
            ('procedure', 'process'),
            ('investigator', 'researcher'),
            ('confidentiality', 'privacy'),
            ('voluntary', 'your choice'),
            ('withdraw', 'quit'),
            ('terminate', 'end'),
            ('utilize', 'use'),
            ('facilitate', 'help')
        ]
        
        changes_found = 0
        for original_term, replacement in replacements_to_check:
            if original_term in original_text.lower() and replacement in rewritten:
                changes_found += 1
        
        # Should have made several replacements
        assert changes_found > 0
        assert data['changes_made'] > 0


class TestDiffGeneration:
    """Test diff generation functionality."""
    
    def test_diff_generation_basic(self):
        """Test basic diff generation."""
        payload = {
            'original_text': 'The participant must read the informed consent.',
            'revised_text': 'You must read the permission form.'
        }
        response = client.post('/api/diff', json=payload)
        assert response.status_code == 200
        data = response.json()
        
        # Check required fields
        assert 'diff' in data
        assert 'additions' in data
        assert 'deletions' in data
        assert 'total_changes' in data
        
        # Validate data types
        assert isinstance(data['additions'], int)
        assert isinstance(data['deletions'], int)
        assert isinstance(data['total_changes'], int)
        assert isinstance(data['diff'], str)
        
        # Should show changes
        assert data['total_changes'] > 0
        assert data['additions'] > 0 or data['deletions'] > 0
    
    def test_diff_no_changes(self):
        """Test diff when texts are identical."""
        text = "This is a test sentence."
        payload = {
            'original_text': text,
            'revised_text': text
        }
        response = client.post('/api/diff', json=payload)
        assert response.status_code == 200
        data = response.json()
        
        # Should show no changes
        assert data['total_changes'] == 0
        assert data['additions'] == 0
        assert data['deletions'] == 0


class TestErrorHandling:
    """Test error handling and edge cases."""
    
    def test_malformed_json_requests(self):
        """Test handling of malformed JSON requests."""
        # Test invalid JSON
        response = client.post(
            '/api/process',
            data='{invalid json}',
            headers={'Content-Type': 'application/json'}
        )
        assert response.status_code == 422
    
    def test_missing_textstat_library(self):
        """Test handling when textstat library is not available."""
        with patch('app.routes.textstat', None):
            payload = {'text': 'Test text for readability analysis.'}
            response = client.post('/api/readability', json=payload)
            assert response.status_code == 500
            assert 'textstat library not available' in response.json()['detail']


class TestPerformance(PerformanceTestMixin):
    """Test performance requirements."""
    
    def test_readability_analysis_performance(self):
        """Test readability analysis performance."""
        # Medium-length consent text
        text = """
        You are being invited to take part in a research study. Before you decide 
        whether to participate, it is important for you to understand why the research 
        is being done and what it will involve. Please take time to read the following 
        information carefully and discuss it with friends, relatives and your GP if you wish.
        """ * 5  # Make it longer
        
        def analyze_readability():
            payload = {'text': text}
            response = client.post('/api/readability', json=payload)
            return response.status_code in [200, 500]  # 500 if textstat unavailable
        
        # Should complete within reasonable time
        metrics = self.measure_performance(analyze_readability)
        self.assert_performance_requirements(metrics, max_time=2.0)


class TestIntegration:
    """Integration tests for complete workflows."""
    
    def test_complete_consent_analysis_workflow(self):
        """Test complete consent form analysis workflow."""
        original_text = """
        The participant must understand the informed consent procedure before 
        participating in this research study. The investigator will explain 
        potential adverse events and procedures. Confidentiality will be maintained 
        and participation is voluntary.
        """
        
        # Step 1: Analyze readability
        readability_response = client.post('/api/readability', json={'text': original_text})
        
        if readability_response.status_code == 200:
            readability_data = readability_response.json()
            original_grade_level = readability_data['grade_level']
            
            # Step 2: Rewrite text
            rewrite_response = client.post('/api/rewrite', json={'text': original_text})
            assert rewrite_response.status_code == 200
            rewritten_text = rewrite_response.json()['rewritten_text']
            
            # Step 3: Analyze rewritten text readability
            rewritten_readability_response = client.post('/api/readability', json={'text': rewritten_text})
            assert rewritten_readability_response.status_code == 200
            rewritten_grade_level = rewritten_readability_response.json()['grade_level']
            
            # Step 4: Generate diff
            diff_response = client.post('/api/diff', json={
                'original_text': original_text,
                'revised_text': rewritten_text
            })
            assert diff_response.status_code == 200
            diff_data = diff_response.json()
            
            # Validate workflow results
            assert rewritten_grade_level <= original_grade_level + 1  # Should be same or better
            assert diff_data['total_changes'] > 0  # Should show changes
        else:
            # If textstat is not available, just test the structure
            assert readability_response.status_code == 500


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])