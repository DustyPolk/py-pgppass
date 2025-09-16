from setuptools import setup, find_packages

setup(
    name="py-pass",
    version="0.1.0",
    packages=find_packages(),
    entry_points={
        "console_scripts": [
            "py-pass=pypass.cli:app",
        ],
    },
)