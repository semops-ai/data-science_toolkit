"""
Setup script for the Data Science Toolkit package.
"""

from setuptools import setup, find_packages

setup(
    name="data-science-toolkit",
    version="0.1.0",
    description="Comprehensive containerized data science toolkit",
    author="Data Science Team",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "pandas>=1.5.0",
        "numpy>=1.24.0",
        "matplotlib>=3.6.0",
        "seaborn>=0.12.0",
        "scikit-learn>=1.2.0",
        "ydata-profiling>=4.0.0",
        "sdv>=1.0.0",
        "faker>=18.0.0",
        "python-dotenv>=1.0.0",
        "pydantic>=2.0.0",
        "joblib>=1.2.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=22.0.0",
            "isort>=5.0.0",
        ]
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.11",
    ],
)