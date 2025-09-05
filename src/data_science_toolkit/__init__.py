"""
Data Science Toolkit - Comprehensive containerized toolkit for data analysis, ML, and synthetic data generation.
"""

try:
    from ._version import version as __version__
except ImportError:
    __version__ = "unknown"

__author__ = "Your Name"
__email__ = "your.email@example.com"

# Core modules
from .core import *
from .data import *
from .models import *
from .utils import *

__all__ = [
    "__version__",
    "__author__", 
    "__email__",
]