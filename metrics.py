"""
Metrics Collection Module
==========================

Track and report metrics for reverse engineering operations.
"""

import time
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, Optional
import json
from pathlib import Path


@dataclass
class AnalysisMetrics:
    """Metrics for code analysis phase."""
    
    start_time: float = field(default_factory=time.time)
    end_time: Optional[float] = None
    files_analyzed: int = 0
    directories_scanned: int = 0
    api_calls: int = 0
    tokens_used: int = 0
    errors_count: int = 0
    
    @property
    def duration(self) -> float:
        """Get duration in seconds."""
        if self.end_time is None:
            return time.time() - self.start_time
        return self.end_time - self.start_time
    
    def finish(self) -> None:
        """Mark analysis as finished."""
        self.end_time = time.time()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['duration_seconds'] = self.duration
        return data


@dataclass
class SpecificationMetrics:
    """Metrics for specification generation phase."""
    
    start_time: float = field(default_factory=time.time)
    end_time: Optional[float] = None
    spec_size_bytes: int = 0
    feature_count: int = 0
    api_calls: int = 0
    tokens_used: int = 0
    
    @property
    def duration(self) -> float:
        """Get duration in seconds."""
        if self.end_time is None:
            return time.time() - self.start_time
        return self.end_time - self.start_time
    
    def finish(self) -> None:
        """Mark specification generation as finished."""
        self.end_time = time.time()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['duration_seconds'] = self.duration
        return data


@dataclass
class ExplorationMetrics:
    """Metrics for dynamic exploration phase."""
    
    start_time: float = field(default_factory=time.time)
    end_time: Optional[float] = None
    pages_visited: int = 0
    interactions_performed: int = 0
    screenshots_taken: int = 0
    api_calls_observed: int = 0
    
    @property
    def duration(self) -> float:
        """Get duration in seconds."""
        if self.end_time is None:
            return time.time() - self.start_time
        return self.end_time - self.start_time
    
    def finish(self) -> None:
        """Mark exploration as finished."""
        self.end_time = time.time()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['duration_seconds'] = self.duration
        return data


@dataclass
class ReverseEngineeringMetrics:
    """Overall metrics for the entire reverse engineering process."""
    
    start_time: float = field(default_factory=time.time)
    end_time: Optional[float] = None
    project_name: str = ""
    model_used: str = ""
    output_format: str = "json"
    
    analysis: AnalysisMetrics = field(default_factory=AnalysisMetrics)
    specification: Optional[SpecificationMetrics] = None
    exploration: Optional[ExplorationMetrics] = None
    
    @property
    def duration(self) -> float:
        """Get total duration in seconds."""
        if self.end_time is None:
            return time.time() - self.start_time
        return self.end_time - self.start_time
    
    def finish(self) -> None:
        """Mark entire process as finished."""
        self.end_time = time.time()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'project_name': self.project_name,
            'model_used': self.model_used,
            'output_format': self.output_format,
            'total_duration_seconds': self.duration,
            'start_time': self.start_time,
            'end_time': self.end_time,
            'analysis': self.analysis.to_dict() if self.analysis else None,
            'specification': self.specification.to_dict() if self.specification else None,
            'exploration': self.exploration.to_dict() if self.exploration else None,
        }
    
    def save(self, output_path: Path) -> None:
        """
        Save metrics to JSON file.
        
        Args:
            output_path: Path to save metrics file
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    def print_summary(self) -> None:
        """Print a human-readable summary of metrics."""
        from utils import format_duration, format_file_size
        
        print("\n" + "=" * 70)
        print("  METRICS SUMMARY")
        print("=" * 70)
        print(f"\nProject: {self.project_name}")
        print(f"Model: {self.model_used}")
        print(f"Total Duration: {format_duration(self.duration)}")
        
        if self.analysis:
            print(f"\n📊 Analysis Phase:")
            print(f"   Duration: {format_duration(self.analysis.duration)}")
            print(f"   Files Analyzed: {self.analysis.files_analyzed}")
            print(f"   Directories Scanned: {self.analysis.directories_scanned}")
            print(f"   API Calls: {self.analysis.api_calls}")
            if self.analysis.errors_count > 0:
                print(f"   Errors: {self.analysis.errors_count}")
        
        if self.exploration:
            print(f"\n🔍 Exploration Phase:")
            print(f"   Duration: {format_duration(self.exploration.duration)}")
            print(f"   Pages Visited: {self.exploration.pages_visited}")
            print(f"   Interactions: {self.exploration.interactions_performed}")
            print(f"   Screenshots: {self.exploration.screenshots_taken}")
        
        if self.specification:
            print(f"\n📝 Specification Phase:")
            print(f"   Duration: {format_duration(self.specification.duration)}")
            print(f"   Features: {self.specification.feature_count}")
            if self.specification.spec_size_bytes > 0:
                print(f"   Spec Size: {format_file_size(self.specification.spec_size_bytes)}")
        
        print()
