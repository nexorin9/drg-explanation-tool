from setuptools import setup, find_packages

setup(
    name="drg-explanation-tool",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "pandas>=2.1.0",
        "pyyaml>=6.0.1",
        "anthropic>=0.18.0",
        "fastapi>=0.109.0",
        "uvicorn[standard]>=0.27.0",
        "pydantic>=2.5.0",
        "rich>=13.7.0",
        "click>=8.1.7",
        "python-dotenv>=1.0.0",
    ],
    python_requires=">=3.11",
    entry_points={
        "console_scripts": [
            "drg-explainer=src.cli.main:main",
        ],
    },
)
