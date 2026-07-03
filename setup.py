from setuptools import setup, find_packages

setup(
    name="configmaster",
    version="1.0.0",
    description="Network Device Manager — Perl/Python config automation for Linux network infrastructure",
    author="ConfigMaster",
    packages=find_packages(exclude=["tests", "tests.*"]),
    python_requires=">=3.10",
    install_requires=[
        "pyyaml>=6.0",
        "jinja2>=3.1",
        "paramiko>=3.4",
        "flask>=3.0",
    ],
    entry_points={
        "console_scripts": [
            "cm-validate=scripts.validate:main",
            "cm-deploy=scripts.deploy:main",
            "cm-report=scripts.report:main",
            "cm-dashboard=scripts.dashboard:main",
        ],
    },
)
