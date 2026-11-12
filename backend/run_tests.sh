#!/bin/bash
cd "$(dirname "$0")"
source ../.venv/bin/activate
pytest tests/ -v --tb=short
