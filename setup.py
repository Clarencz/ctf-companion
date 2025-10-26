from setuptools import setup, find_packages

setup(
    name="ctf-companion",
    version="3.0.0",
    description="MCP-Powered AI Assistant for CTF Challenges",
    author="TWFiZWFy",
    packages=find_packages(),
    install_requires=[
        "anthropic>=0.40.0",
        "openai>=1.50.0",
        "google-generativeai>=0.3.0",
        "textual>=0.47.0",
        "rich>=13.0.0",
    ],
    entry_points={
        "console_scripts": [
            "ctf=ctf_companion.main:main",
        ],
    },
    python_requires=">=3.8",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: POSIX :: Linux",
    ],
)