from setuptools import setup, find_packages

setup(
    name="omnidimension",
    version="0.7.1",
    packages=find_packages() + ["omnidim_mcp_server"],
    install_requires=["requests"],
    extras_require={
        "mcp": ["fastapi>=0.95.0", "uvicorn>=0.21.0", "fastmcp>=0.1.0", "pydantic>=1.10.0"]
    },
    entry_points={
        "console_scripts": [
            "omnidim-mcp-server=omnidim_mcp_server.main:create_app",
        ],
    },
    author="OmniDimension",
    author_email="support@omnidim.io",
    description="Official Python SDK for OmniDimension: build AI voice agents that answer and place phone calls, run call campaigns, and automate workflows and WhatsApp.",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://docs.omnidim.io/docs/sdks/python",
    project_urls={
        "Documentation": "https://docs.omnidim.io/docs/sdks/python",
        "Source": "https://github.com/Omnidim/omnidim-python-sdk",
        "Releases": "https://github.com/Omnidim/omnidim-python-sdk/releases",
        "Issues": "https://github.com/Omnidim/omnidim-python-sdk/issues",
    },
    keywords=["omnidimension", "voice-ai", "voice-agents", "phone-calls", "call-campaigns", "whatsapp", "mcp", "sdk"],
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Communications :: Telephony",
    ],
    python_requires=">=3.6",
)