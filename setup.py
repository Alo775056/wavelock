"""Builds the macOS app:  pip install -r requirements.txt py2app && python setup.py py2app"""
import sys

from setuptools import setup

from wavelock import __version__

sys.setrecursionlimit(5000)
setup(
    app=["WaveLock.py"],
    name="WaveLock",
    version=__version__,
    data_files=[("ui", ["wavelock/ui/index.html", "wavelock/ui/i18n.js"])],
    options={"py2app": {
        "iconfile": "assets/WaveLock.icns",
        "packages": ["wavelock", "numpy", "scipy", "webview"],
        "plist": {
            "CFBundleName": "WaveLock", "CFBundleDisplayName": "WaveLock",
            "CFBundleIdentifier": "io.github.wavelock", "CFBundleShortVersionString": __version__,
            "CFBundleVersion": __version__, "NSHighResolutionCapable": True, "LSMinimumSystemVersion": "12.0",
        },
    }},
)
