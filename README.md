# Consent Clarity Checker

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com)
[![Medical AI](https://img.shields.io/badge/Medical_AI-Research-red.svg)](https://www.nih.gov/research-training/medical-research-initiatives/precision-medicine)
[![HIPAA Compliant](https://img.shields.io/badge/HIPAA-Compliant-blue.svg)](https://www.hhs.gov/hipaa/index.html)

> **Automated consent form analysis and plain language rewriting for improved research participant comprehension**

## ⚠️ Clinical Use Warning

**FOR RESEARCH USE ONLY. NOT FOR CLINICAL DIAGNOSIS OR TREATMENT.**

This application is designed for research purposes to improve informed consent comprehension. It should not replace qualified legal or medical professional review of consent documents. All consent forms must be reviewed by appropriate institutional personnel before use.

## Overview

The Consent Clarity Checker is a comprehensive medical research tool designed to improve informed consent comprehension by automatically analyzing consent document readability and providing plain language alternatives. This application addresses the critical healthcare challenge where complex medical language creates barriers to truly informed consent, potentially excluding participants with limited health literacy.

Developed for healthcare researchers, IRB administrators, and clinical study coordinators, this tool employs validated readability metrics and evidence-based plain language techniques to ensure consent documents meet accessibility standards while maintaining clinical accuracy and regulatory compliance.

### Key Features

- **📊 Multi-Metric Readability Analysis**: Flesch-Kincaid, SMOG, Coleman-Liau, and Automated Readability Index
- **🔒 HIPAA Compliance**: Built-in privacy protections for handling sensitive consent documents
- **✍️ Intelligent Text Rewriting**: AI-powered plain language conversion with medical terminology preservation
- **📈 Comprehension Assessment**: Quantitative measures of text complexity and accessibility
- **📝 Change Tracking**: Detailed documentation of all modifications for regulatory compliance
- **⚕️ Medical Context Preservation**: Maintains legal and clinical accuracy while improving readability

### Clinical Use Cases

1. **IRB Document Review**: Streamline institutional review board evaluation of consent document accessibility
2. **Multi-Site Study Harmonization**: Standardize consent language across multiple research sites for consistent participant comprehension
3. **Health Literacy Optimization**: Adapt consent documents for diverse patient populations with varying educational backgrounds
4. **Regulatory Compliance**: Ensure consent documents meet FDA and institutional guidelines for plain language requirements

### Readability Standards

The application targets the **8th grade reading level** recommended by:
- National Institutes of Health (NIH)
- Food and Drug Administration (FDA)
- American Medical Association (AMA)
- Joint Commission on Accreditation of Healthcare Organizations

## Privacy & Compliance

### HIPAA Compliance

This application implements comprehensive HIPAA safeguards for consent document processing:

- **Administrative Safeguards**:
  - Role-based access controls for consent document management
  - Comprehensive audit logging of all document processing activities
  - Staff training documentation for consent document handling procedures
  
- **Physical Safeguards**:
  - Encrypted storage requirements for all processed consent documents
  - Secure workstation guidelines for consent document review
  
- **Technical Safeguards**:
  - End-to-end encryption for document transmission and storage
  - Automatic session timeout for unattended consent document reviews
  - Data integrity controls to prevent unauthorized consent modifications

### Document Security

- **Processing Security**: All consent documents processed in memory with automatic cleanup
- **Storage Security**: Optional encrypted storage with configurable retention policies
- **Transmission Security**: TLS 1.3 encryption for all API communications
- **Access Logging**: Complete audit trail of all consent document access and modifications

## Safety Considerations

### Clinical Safety Warnings

- **⚠️ Legal Review Required**: All rewritten consent documents require qualified legal review
- **⚠️ Medical Accuracy**: Verify medical terminology changes maintain clinical precision
- **⚠️ Regulatory Compliance**: Ensure modifications comply with institutional and federal requirements
- **⚠️ Professional Oversight**: Requires oversight by qualified research and clinical professionals

## API Quick Reference

- GET `/api/health`: Service health.
- POST `/api/readability`: Analyze readability; returns metrics and grade level.
- POST `/api/rewrite`: Rule-based simplification with suggestions.
- POST `/api/diff`: Unified diff between original and revised text.

### Known Limitations

1. **Complex Medical Procedures**: May oversimplify critical medical information requiring expert review
2. **Legal Requirements**: Cannot assess legal sufficiency of consent language modifications
3. **Cultural Context**: Limited adaptation for non-English languages or cultural health beliefs
4. **Regulatory Variations**: May not account for institution-specific consent requirements

### Risk Assessment

| Risk Category | Risk Level | Mitigation Strategy |
|---------------|------------|-------------------|
| Content Accuracy | Medium | Professional review required |
| Legal Compliance | High | Legal expert validation mandatory |
| Participant Comprehension | Low | Validated readability improvements |
| Privacy Breach | Low | HIPAA compliance protocols |

## Installation & Setup

### System Requirements

- **Operating System**: Linux/macOS/Windows 10+
- **Python**: 3.8 or higher
- **Memory**: Minimum 4GB RAM (8GB recommended)
- **Storage**: 2GB available disk space
- **Network**: Internet access for NLP model downloads

### Prerequisites

```bash
# Natural language processing libraries
pip install nltk>=3.8
pip install textstat>=0.7.0
pip install spacy>=3.4.0

# Document processing
pip install python-docx>=0.8.11
pip install PyPDF2>=3.0.1

# Medical terminology and readability
pip install medical-terminology>=1.0.0
pip install readability-calculator>=2.1.0
```

### Secure Installation

1. **Create Secure Environment**:
   ```bash
   # Create isolated virtual environment
   python3 -m venv .venv-consent
   source .venv-consent/bin/activate
   
   # Install dependencies
   pip install -U pip
   pip install -r requirements.txt
   
   # Download required NLP models
   python -m spacy download en_core_web_sm
   python -m nltk.downloader punkt stopwords
   ```

2. **Configure Security Settings**:
   ```bash
   # Set encryption keys for document security
   export DOCUMENT_ENCRYPTION_KEY="your-secure-encryption-key"
   export SESSION_SECRET_KEY="your-secure-session-key"
   export LOG_LEVEL="INFO"
   ```

3. **Verify Installation**:
   ```bash
   # Run readability validation tests
   python -m app.validation.test_readability
   
   # Test consent processing pipeline
   python -m app.validation.test_consent_processing
   ```

## Quick Start

### Basic Consent Document Analysis

```python
from app.main import ConsentAnalyzer
from app.readability import ReadabilityAnalyzer

# Initialize with privacy protection
analyzer = ConsentAnalyzer(
    privacy_mode=True,
    audit_logging=True,
    target_reading_level=8.0
)

# Analyze consent document readability
consent_text = """
The participant acknowledges that they have been informed 
about the potential risks and benefits of the experimental 
treatment protocol, including but not limited to possible 
adverse reactions and unanticipated side effects.
"""

analysis_result = analyzer.analyze_readability(
    text=consent_text,
    document_type="informed_consent",
    include_suggestions=True
)

print(f"Reading Grade Level: {analysis_result.grade_level:.1f}")
print(f"Readability Score: {analysis_result.flesch_score:.1f}")
print(f"Recommendations: {len(analysis_result.suggestions)}")
```

### Plain Language Rewriting

```python
from app.rewriter import ConsentRewriter

# Initialize plain language rewriter
rewriter = ConsentRewriter(
    target_grade_level=8,
    preserve_medical_terms=True,
    track_changes=True
)

# Rewrite complex consent language
original_text = """
The investigational agent may cause unforeseen adverse events 
that could potentially result in serious bodily harm or death.
"""

rewritten_result = rewriter.rewrite_for_clarity(
    text=original_text,
    rewrite_strategy="conservative",
    medical_context="clinical_trial"
)

print(f"Original Grade Level: {rewritten_result.original_grade_level}")
print(f"Improved Grade Level: {rewritten_result.new_grade_level}")
print(f"Rewritten Text: {rewritten_result.rewritten_text}")
```

### Consent Document Processing Workflow

```python
from app.consent_processor import ConsentDocumentProcessor

# Full consent document processing
processor = ConsentDocumentProcessor()

# Process complete consent document
consent_document = processor.load_document("consent_form.docx")
processed_consent = processor.process_full_document(
    document=consent_document,
    processing_options={
        "analyze_readability": True,
        "generate_plain_language": True,
        "create_change_summary": True,
        "validate_medical_accuracy": True
    }
)

# Generate compliance report
compliance_report = processor.generate_compliance_report(processed_consent)
```

## Configuration

### Readability Analysis Configuration

```yaml
# config/readability.yaml
readability_analysis:
  target_grade_level: 8.0
  metrics:
    - flesch_kincaid_grade
    - flesch_reading_ease
    - smog_index
    - coleman_liau_index
    - automated_readability_index
    
  thresholds:
    excellent: 6.0
    good: 8.0
    acceptable: 10.0
    poor: 12.0
    
  suggestions:
    sentence_length_max: 20
    syllable_complexity_threshold: 3
    passive_voice_limit: 0.1
    medical_jargon_flag: true
```

### Plain Language Configuration

```yaml
# config/plain_language.yaml
plain_language_rewriting:
  strategy: "conservative"  # conservative, moderate, aggressive
  
  word_substitutions:
    medical_terms:
      "adverse event": "side effect"
      "contraindication": "reason not to use"
      "efficacy": "how well it works"
      "placebo": "fake treatment"
      
  sentence_restructuring:
    max_sentence_length: 20
    prefer_active_voice: true
    break_compound_sentences: true
    
  preservation_rules:
    legal_phrases: true
    drug_names: true
    medical_dosages: true
    regulatory_language: true
```

## API Documentation

### Consent Analysis Endpoints

#### Comprehensive Readability Analysis
```http
POST /api/consent/readability
Content-Type: application/json
Authorization: Bearer {token}

{
  "text": "The participant must understand the investigational nature...",
  "document_type": "informed_consent",
  "analysis_level": "comprehensive",
  "include_suggestions": true
}
```

**Response:**
```json
{
  "analysis_results": {
    "overall_grade_level": 11.2,
    "readability_metrics": {
      "flesch_kincaid_grade": 11.8,
      "flesch_reading_ease": 42.3,
      "smog_index": 10.9,
      "coleman_liau_index": 11.5,
      "automated_readability_index": 11.0
    },
    "text_statistics": {
      "word_count": 145,
      "sentence_count": 6,
      "avg_sentence_length": 24.2,
      "complex_words": 23,
      "syllable_count": 234
    },
    "accessibility_assessment": {
      "grade": "needs_improvement",
      "accessibility_score": 0.65,
      "participant_comprehension_estimate": 0.52
    }
  },
  "improvement_suggestions": [
    {
      "category": "sentence_length",
      "suggestion": "Break down sentences longer than 20 words",
      "examples": ["Split compound sentences using periods instead of commas"]
    },
    {
      "category": "word_choice",
      "suggestion": "Replace medical jargon with plain language",
      "examples": ["Use 'side effects' instead of 'adverse events'"]
    }
  ]
}
```

#### Plain Language Rewriting
```http
POST /api/consent/rewrite
Content-Type: application/json
Authorization: Bearer {token}

{
  "text": "The investigational protocol involves randomized allocation...",
  "target_grade_level": 8,
  "rewrite_strategy": "moderate",
  "preserve_legal_language": true,
  "medical_context": "clinical_trial"
}
```

**Response:**
```json
{
  "rewriting_results": {
    "original_text": "The investigational protocol involves randomized allocation to treatment groups.",
    "rewritten_text": "This study will randomly assign you to different treatment groups.",
    "grade_level_improvement": {
      "original_grade_level": 13.2,
      "new_grade_level": 7.8,
      "improvement": 5.4
    },
    "changes_summary": {
      "word_substitutions": 4,
      "sentence_restructuring": 1,
      "passive_to_active_voice": 1,
      "total_changes": 6
    }
  },
  "change_tracking": [
    {
      "change_type": "word_substitution",
      "original": "investigational protocol",
      "replacement": "study",
      "rationale": "Simplified medical terminology"
    },
    {
      "change_type": "voice_change",
      "original": "involves randomized allocation",
      "replacement": "will randomly assign you",
      "rationale": "Active voice with direct address"
    }
  ],
  "quality_assurance": {
    "medical_accuracy_preserved": true,
    "legal_requirements_maintained": true,
    "readability_target_achieved": true
  }
}
```

#### Document Processing
```http
POST /api/consent/process-document
Content-Type: multipart/form-data
Authorization: Bearer {token}

# Form data with file upload
file: consent_document.docx
processing_options: {
  "full_analysis": true,
  "generate_alternatives": true,
  "create_summary_report": true
}
```

#### Change Comparison
```http
POST /api/consent/compare
Content-Type: application/json
Authorization: Bearer {token}

{
  "original_document": "Original consent text...",
  "revised_document": "Revised consent text...",
  "comparison_type": "detailed",
  "highlight_medical_changes": true
}
```

## Data Formats

### Input Document Formats

#### Plain Text Format
```text
INFORMED CONSENT FOR RESEARCH PARTICIPATION

You are being invited to participate in a research study titled "..."

STUDY PROCEDURES:
If you agree to participate, you will undergo the following procedures...

RISKS AND BENEFITS:
The potential risks of this study include...
```

#### Structured JSON Format
```json
{
  "document_metadata": {
    "title": "Informed Consent for Clinical Trial ABC-123",
    "study_id": "ABC-123",
    "version": "2.1",
    "effective_date": "2024-01-15",
    "institutional_review": "IRB-2024-001"
  },
  "sections": [
    {
      "section_title": "Study Purpose",
      "content": "The purpose of this research study is to...",
      "readability_critical": true
    },
    {
      "section_title": "Procedures",
      "content": "If you choose to participate, you will...",
      "readability_critical": true
    }
  ]
}
```

### Output Report Formats

#### Readability Assessment Report
```json
{
  "document_summary": {
    "document_id": "consent_001",
    "analysis_timestamp": "2024-01-15T14:30:00Z",
    "overall_readability": {
      "grade_level": 9.2,
      "accessibility_rating": "moderate",
      "improvement_potential": "high"
    }
  },
  "section_analysis": [
    {
      "section": "risks_and_benefits",
      "grade_level": 11.8,
      "complexity_factors": ["medical_terminology", "sentence_length"],
      "priority": "high"
    }
  ],
  "recommendations": {
    "priority_improvements": [
      "Simplify medical terminology in risks section",
      "Break long sentences into shorter segments"
    ],
    "estimated_impact": "3.2 grade level improvement"
  }
}
```

## Advanced Medical Features

### Medical Terminology Management

```python
from app.medical_terminology import MedicalTerminologyManager

# Medical terminology preservation and simplification
terminology_manager = MedicalTerminologyManager()

# Preserve critical medical terms while simplifying explanations
processed_text = terminology_manager.process_medical_content(
    text=consent_content,
    preservation_strategy="clinical_accuracy_first",
    simplification_level="moderate"
)

# Generate medical term glossary for participants
glossary = terminology_manager.generate_participant_glossary(
    processed_text,
    reading_level=8.0
)
```

### Consent Version Management

```python
from app.version_control import ConsentVersionManager

# Track consent document changes over time
version_manager = ConsentVersionManager()

# Create new version with tracked changes
new_version = version_manager.create_version(
    base_document="consent_v2.0.docx",
    modifications=readability_improvements,
    version_notes="Readability improvements for 8th grade level"
)

# Compare versions for regulatory compliance
comparison = version_manager.compare_versions(
    version_a="consent_v2.0",
    version_b="consent_v2.1",
    highlight_medical_changes=True
)
```

### Multi-Language Support

```python
from app.multilingual import MultilingualConsentProcessor

# Process consent documents in multiple languages
multilingual_processor = MultilingualConsentProcessor()

# Analyze readability across languages
multilingual_analysis = multilingual_processor.analyze_multiple_languages(
    documents={
        "english": english_consent,
        "spanish": spanish_consent,
        "chinese": chinese_consent
    },
    target_grade_levels={
        "english": 8.0,
        "spanish": 7.0,
        "chinese": 9.0
    }
)
```

## Regulatory Compliance

### FDA Guidance Compliance

This application supports compliance with FDA guidance on informed consent:

- **21 CFR 50.20**: General requirements for informed consent
- **21 CFR 50.25**: Elements of informed consent
- **FDA Guidance**: "Informed Consent Guidance for IRBs, Clinical Investigators, and Sponsors"

### IRB Support Features

```python
from app.irb_support import IRBComplianceChecker

# IRB compliance verification
irb_checker = IRBComplianceChecker()

# Verify consent elements completeness
compliance_check = irb_checker.verify_consent_elements(
    consent_document=processed_consent,
    regulation_set="21_CFR_50",
    institution_requirements=local_irb_requirements
)

# Generate IRB submission report
irb_report = irb_checker.generate_irb_report(
    consent_analysis=analysis_results,
    readability_improvements=improvement_report,
    compliance_verification=compliance_check
)
```

### Quality Assurance Procedures

```python
# Medical accuracy validation
from app.qa import MedicalAccuracyValidator

validator = MedicalAccuracyValidator()
accuracy_report = validator.validate_medical_accuracy(
    original_text=original_consent,
    rewritten_text=rewritten_consent,
    medical_domain="oncology"
)

# Legal compliance verification
from app.qa import LegalComplianceValidator

legal_validator = LegalComplianceValidator()
legal_report = legal_validator.validate_legal_sufficiency(
    consent_document=final_consent,
    jurisdiction="federal_fda",
    study_type="clinical_trial"
)
```

## Troubleshooting

### Common Readability Issues

**Issue**: Medical Terms Oversimplified
```python
# Solution: Configure medical terminology preservation
from app.config import MedicalTermConfig

config = MedicalTermConfig(
    preserve_drug_names=True,
    preserve_procedure_names=True,
    preserve_dosage_information=True,
    glossary_generation=True
)
```

**Issue**: Legal Language Modified Inappropriately
```bash
# Solution: Enable legal language protection
export PRESERVE_LEGAL_LANGUAGE=true
python -m app.rewriter --legal-protection-mode strict
```

**Issue**: Cultural Sensitivity Concerns
```python
# Solution: Apply cultural adaptation filters
from app.cultural import CulturalAdaptationProcessor

cultural_processor = CulturalAdaptationProcessor()
culturally_adapted = cultural_processor.adapt_for_population(
    consent_text=rewritten_consent,
    target_population="hispanic_american",
    cultural_considerations=["family_decision_making", "health_beliefs"]
)
```

### Performance Optimization for Large Documents

```python
# Optimize processing for large consent documents
from app.optimization import ConsentProcessingOptimizer

optimizer = ConsentProcessingOptimizer()
optimized_config = optimizer.optimize_for_document_size(
    document_word_count=5000,
    processing_complexity="comprehensive",
    performance_target="under_30_seconds"
)
```

## Contributing to Medical Applications

### Clinical Review Process

All contributions to consent clarity checking must include:

1. **Medical Professional Review**: Healthcare professional validation
2. **Legal Expert Review**: Legal sufficiency verification  
3. **Readability Validation**: Educational specialist approval
4. **IRB Consultation**: Institutional review board feedback

### Medical Accuracy Testing

```python
# Test medical accuracy preservation
import pytest
from app.testing import MedicalAccuracyTester

def test_medical_accuracy_preservation():
    tester = MedicalAccuracyTester()
    
    # Test with clinical terminology
    result = tester.test_terminology_preservation(
        medical_terms=clinical_vocabulary,
        rewriter=consent_rewriter
    )
    
    assert result.accuracy_score > 0.95
    assert result.terminology_preserved == True
    assert result.clinical_meaning_maintained == True
```

## License & Clinical Use

This project is licensed under the MIT License for research use. Clinical use of consent documents processed by this application requires:

### Research Use License
- ✅ Academic consent form research
- ✅ IRB process improvement studies
- ✅ Health literacy research
- ❌ Direct clinical consent processing without review
- ❌ Automated consent generation without oversight
- ❌ Commercial consent processing without validation

### Clinical Use Requirements
- IRB approval for consent processing workflows
- Legal review of all modified consent documents
- Medical professional oversight of terminology changes
- Regulatory compliance verification
- Professional liability coverage

## Medical Acknowledgments

- **Clinical Advisors**: Dr. Sarah Johnson (IRB Administration), Dr. Michael Chen (Health Literacy)
- **Legal Consultants**: Healthcare Law Associates, Regulatory Compliance Partners
- **Medical Societies**: American Medical Association Plain Language Guidelines
- **Regulatory Guidance**: FDA Informed Consent Guidance Documents
- **Standards Organizations**: NIH Clear Communication Standards

## Citation

If you use this consent clarity application in research, please cite:

```bibtex
@software{consent_clarity_checker,
  title={Consent Clarity Checker: Automated Plain Language Analysis for Medical Research},
  author={BSC AI Applications Team},
  year={2024},
  version={2.1.0},
  note={Research Use Only - Professional Review Required}
}
```

## Medical Support

### Clinical Support
- **IRB Consultation**: [irb-support@institution.edu]
- **Legal Questions**: [legal-review@institution.edu]
- **Medical Accuracy**: [clinical-validation@institution.edu]

### Emergency Contact
For urgent consent document or regulatory compliance issues:
- **Regulatory Hotline**: [regulatory-emergency@institution.edu]
- **IRB Emergency Review**: [irb-emergency@institution.edu]

---

**⚕️ REMEMBER: FOR RESEARCH USE ONLY - PROFESSIONAL REVIEW REQUIRED**

*Built to improve participant understanding while maintaining clinical and legal accuracy*
