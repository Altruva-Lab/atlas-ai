"""
Setup.py for ATLAS-AI package installation
Fine-tuned language model for causal AI reasoning
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="atlas-ai",
    version="0.1.0",
    author="Abdulhakeem Muhammed",
    author_email="contact@altruvalab.io",
    description="ATLAS-AI: Fine-tuned model for understanding AI evolution through causal reasoning",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/altruva-lab/atlas-ai",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Intended Audience :: Education",
        "License :: OSI Approved :: Apache Software License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Education",
    ],
    python_requires=">=3.8",
    keywords=["AI", "causal-reasoning", "education", "language-model", "LINEAGE"],
)
