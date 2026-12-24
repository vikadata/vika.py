import setuptools

with open("README.md", "r") as fh:
    long_description = fh.read()

with open(".version", "r") as fh:
    version_number = fh.read()

setuptools.setup(
    name="vika",
    version=version_number,
    author="vikadata",
    author_email="dev@vikadata.com",
    description="维格表官方 Python SDK",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/vikadata/vika.py",
    packages=[
        "vika", "vika.datasheet", "vika.types", "vika.node", "vika.space", "vika.unit"
    ],
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=["requests>=2.31,<3", "pydantic>=2.5.3,<3", "environs>=9.5,<10", "marshmallow>=3.20,<4"],
)
