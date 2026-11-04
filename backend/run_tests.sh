#!/bin/bash
cd "$(dirname "$0")"
source ../.mac-venv/bin/activate
pytest tests/ -v --tb=short
