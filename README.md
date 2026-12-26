# PyStudio Android Wheels

PEP 503 Simple Repository index hosting prebuilt Android (`arm64-v8a`, 16KB page-aligned) Python wheels via **GitHub Releases + GitHub Pages**.

## Usage

```bash
pip install --extra-index-url https://mahmoud-ahmid.github.io/pystudio-wheels/simple/ <package>
```

## Adding a Wheel

Upload any `.whl` file to a GitHub Release in this repository. The `Publish PEP 503 Wheel Index` workflow automatically updates the index.
