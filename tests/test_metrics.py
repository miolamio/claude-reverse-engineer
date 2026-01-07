"""
Tests for metrics module.
"""

import pytest
import time
from pathlib import Path
import tempfile

from metrics import (
    AnalysisMetrics,
    SpecificationMetrics,
    ExplorationMetrics,
    ReverseEngineeringMetrics,
)


def test_analysis_metrics_duration():
    """Test AnalysisMetrics duration calculation."""
    metrics = AnalysisMetrics()
    time.sleep(0.1)
    
    assert metrics.duration >= 0.1
    
    metrics.finish()
    duration = metrics.duration
    time.sleep(0.1)
    
    # Duration should not change after finish
    assert metrics.duration == duration


def test_analysis_metrics_to_dict():
    """Test AnalysisMetrics conversion to dict."""
    metrics = AnalysisMetrics()
    metrics.files_analyzed = 10
    metrics.directories_scanned = 5
    metrics.finish()
    
    data = metrics.to_dict()
    
    assert data['files_analyzed'] == 10
    assert data['directories_scanned'] == 5
    assert 'duration_seconds' in data
    assert data['duration_seconds'] > 0


def test_specification_metrics():
    """Test SpecificationMetrics basic functionality."""
    metrics = SpecificationMetrics()
    metrics.spec_size_bytes = 1024
    metrics.feature_count = 50
    metrics.finish()
    
    data = metrics.to_dict()
    
    assert data['spec_size_bytes'] == 1024
    assert data['feature_count'] == 50
    assert 'duration_seconds' in data


def test_exploration_metrics():
    """Test ExplorationMetrics basic functionality."""
    metrics = ExplorationMetrics()
    metrics.pages_visited = 5
    metrics.interactions_performed = 10
    metrics.finish()
    
    data = metrics.to_dict()
    
    assert data['pages_visited'] == 5
    assert data['interactions_performed'] == 10


def test_reverse_engineering_metrics_complete():
    """Test complete ReverseEngineeringMetrics."""
    metrics = ReverseEngineeringMetrics()
    metrics.project_name = "test-project"
    metrics.model_used = "claude-sonnet"
    
    metrics.analysis.files_analyzed = 10
    metrics.analysis.finish()
    
    metrics.specification = SpecificationMetrics()
    metrics.specification.feature_count = 50
    metrics.specification.finish()
    
    metrics.finish()
    
    data = metrics.to_dict()
    
    assert data['project_name'] == "test-project"
    assert data['model_used'] == "claude-sonnet"
    assert data['analysis']['files_analyzed'] == 10
    assert data['specification']['feature_count'] == 50
    assert 'total_duration_seconds' in data


def test_reverse_engineering_metrics_save():
    """Test saving metrics to file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        metrics = ReverseEngineeringMetrics()
        metrics.project_name = "test"
        metrics.finish()
        
        output_path = Path(tmpdir) / "metrics.json"
        metrics.save(output_path)
        
        assert output_path.exists()
        
        # Verify JSON is valid
        import json
        with open(output_path) as f:
            data = json.load(f)
        
        assert data['project_name'] == "test"
