#!/bin/bash
# ── Hamza Faisal Portfolio — Start Script ────────────────────────────────
echo ""
echo "  ██╗  ██╗███████╗     ██████╗  ██████╗ ██████╗ ████████╗███████╗"
echo "  ██║  ██║██╔════╝     ██╔══██╗██╔═══██╗██╔══██╗╚══██╔══╝██╔════╝"
echo "  ███████║█████╗       ██████╔╝██║   ██║██████╔╝   ██║   ███████╗"
echo "  ██╔══██║██╔══╝       ██╔═══╝ ██║   ██║██╔══██╗   ██║   ╚════██║"
echo "  ██║  ██║██║          ██║     ╚██████╔╝██║  ██║   ██║   ███████║"
echo "  ╚═╝  ╚═╝╚═╝          ╚═╝      ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝"
echo ""
echo "  Hamza Faisal — AI Developer Portfolio"
echo "  ─────────────────────────────────────"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "  ERROR: Python 3 is required. Install from https://python.org"
    exit 1
fi

# Install dependencies if needed
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "  Installing dependencies..."
    pip install -r requirements.txt -q
fi

echo "  Starting server..."
echo ""
echo "  Portfolio:   http://localhost:8000"
echo "  Admin Panel: http://localhost:8000/admin"
echo "  Blog:        http://localhost:8000/blog"
echo ""
echo "  Admin credentials:"
echo "    Username: hamzafolio"
echo "    Password: Fhoxr7720"
echo ""
echo "  Press Ctrl+C to stop"
echo "  ─────────────────────────────────────"
echo ""

python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
