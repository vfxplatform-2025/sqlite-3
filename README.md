# sqlite 3.44.0 (Major v3)

VFX Platform 2025 compatible build package for sqlite.

## Package Information

- **Package Name**: sqlite
- **Version**: 3.44.0
- **Major Version**: 3
- **Repository**: vfxplatform-2025/sqlite-3
- **Description**: SQLite Database Engine for VFX Platform

## Build Instructions

```bash
rez-build -i
```

## Package Structure

```
sqlite/
├── 3.44.0/
│   ├── package.py      # Rez package configuration
│   ├── rezbuild.py     # Build script
│   ├── get_source.sh   # Source download script (if applicable)
│   └── README.md       # This file
```

## Installation

When built with `install` target, installs to: `/core/Linux/APPZ/packages/sqlite/3.44.0`

## Version Strategy

This repository contains **Major Version 3** of sqlite. Different major versions are maintained in separate repositories:

- Major v3: `vfxplatform-2025/sqlite-3`

## VFX Platform 2025

This package is part of the VFX Platform 2025 initiative, ensuring compatibility across the VFX industry standard software stack.
