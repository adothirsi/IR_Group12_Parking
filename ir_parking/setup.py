from glob import glob
from pathlib import Path

from setuptools import find_packages, setup

PACKAGE = "ir_parking"


def tree(folder):
    """data_files entries that copy a folder tree into share/ir_parking, keeping sub-folders."""
    entries = {}
    for path in Path(folder).rglob("*"):
        if path.is_file():
            entries.setdefault(str(Path("share") / PACKAGE / path.parent), []).append(str(path))
    return list(entries.items())


setup(
    name=PACKAGE,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + PACKAGE]),
        ("share/" + PACKAGE, ["package.xml"]),
        ("share/" + PACKAGE + "/launch", glob("launch/*.launch.py")),
        *tree("config"),
        *tree("models"),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    description="SLAM-based autonomous reverse perpendicular parking (IR Group 12)",
    license="MIT",
    entry_points={
        "console_scripts": [
            "generate_scene = ir_parking.wp1_simulation.generate_scene:main",
            "supervisor_node = ir_parking.wp6_control.supervisor_node:main",
            "evaluator_node = ir_parking.wp4_evaluation.evaluator_node:main",
            "reference_label = ir_parking.wp4_evaluation.reference_labels:main",
        ],
    },
)
