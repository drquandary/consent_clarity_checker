import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root():
    response = client.get('/')
    assert response.status_code == 200
    assert 'Consent Clarity Checker' in response.json().get('detail', '')


def test_process_data():
    payload = {'sample_id': 1, 'value': 2.0}
    response = client.post('/api/process', json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data['sample_id'] == 1
    assert data['result'] == 4.0


def test_health():
    response = client.get('/api/health')
    assert response.status_code == 200
    assert response.json().get('status') == 'ok'


def test_process_includes_csv_value_when_present():
    payload = {'sample_id': 1, 'value': 1.0}
    response = client.post('/api/process', json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data.get('csv_value') == 0.5


def test_readability_analysis():
    """Test readability analysis endpoint."""
    payload = {
        'text': 'The participant must read and understand the informed consent procedure before we can initiate the research study.'
    }
    response = client.post('/api/readability', json=payload)
    assert response.status_code == 200
    data = response.json()
    
    assert 'metrics' in data
    assert 'grade_level' in data
    assert 'suggestions' in data
    assert 'text_stats' in data
    assert isinstance(data['grade_level'], (int, float))
    assert isinstance(data['suggestions'], list)


def test_readability_empty_text():
    """Test readability with empty text."""
    payload = {'text': ''}
    response = client.post('/api/readability', json=payload)
    assert response.status_code == 400


def test_rewrite_consent():
    """Test consent text rewriting endpoint."""
    payload = {
        'text': 'The participant must understand the informed consent procedure before we initiate the study.',
        'target_grade_level': 8
    }
    response = client.post('/api/rewrite', json=payload)
    assert response.status_code == 200
    data = response.json()
    
    assert 'original_text' in data
    assert 'rewritten_text' in data
    assert 'suggestions' in data
    assert 'changes_made' in data
    
    # Check that simplifications were applied
    assert 'you' in data['rewritten_text'].lower()
    assert 'permission form' in data['rewritten_text'].lower()


def test_rewrite_empty_text():
    """Test rewriting with empty text."""
    payload = {'text': ''}
    response = client.post('/api/rewrite', json=payload)
    assert response.status_code == 400


def test_diff_generation():
    """Test diff generation endpoint."""
    payload = {
        'original_text': 'The participant must read the informed consent.',
        'revised_text': 'You must read the permission form.'
    }
    response = client.post('/api/diff', json=payload)
    assert response.status_code == 200
    data = response.json()
    
    assert 'diff' in data
    assert 'additions' in data
    assert 'deletions' in data
    assert 'total_changes' in data
    assert isinstance(data['additions'], int)
    assert isinstance(data['deletions'], int)


def test_complex_readability_text():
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
    assert response.status_code == 200
    data = response.json()
    
    # Complex text should have high grade level
    assert data['grade_level'] > 10
    assert len(data['suggestions']) > 0


def test_rewrite_suggestions_tracking():
    """Test that rewrite suggestions track specific changes."""
    original = "The participant must provide informed consent regarding adverse events and procedures."
    payload = {'text': original}
    response = client.post('/api/rewrite', json=payload)
    assert response.status_code == 200
    data = response.json()
    
    # Should track multiple replacements
    assert data['changes_made'] > 0
    suggestion_text = ' '.join(data['suggestions']).lower()
    assert 'informed consent' in suggestion_text or 'participant' in suggestion_text


def test_diff_no_changes():
    """Test diff when texts are identical."""
    text = "This is a test sentence."
    payload = {
        'original_text': text,
        'revised_text': text
    }
    response = client.post('/api/diff', json=payload)
    assert response.status_code == 200
    data = response.json()
    
    assert data['total_changes'] == 0
    assert data['additions'] == 0
    assert data['deletions'] == 0


def test_integration_readability_rewrite_diff():
    """Test integration: readability -> rewrite -> diff."""
    original_text = "The participant must understand the informed consent procedure."
    
    # 1. Analyze readability
    readability_response = client.post('/api/readability', json={'text': original_text})
    assert readability_response.status_code == 200
    
    # 2. Rewrite text
    rewrite_response = client.post('/api/rewrite', json={'text': original_text})
    assert rewrite_response.status_code == 200
    rewritten_text = rewrite_response.json()['rewritten_text']
    
    # 3. Generate diff
    diff_response = client.post('/api/diff', json={
        'original_text': original_text,
        'revised_text': rewritten_text
    })
    assert diff_response.status_code == 200
    
    # Should show changes were made
    diff_data = diff_response.json()
    assert diff_data['total_changes'] > 0