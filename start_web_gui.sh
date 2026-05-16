#!/bin/bash

# Ensure we are in the project root
cd /home/andres/docker_open5gs

# Ask for sudo upfront so background tasks don't crash waiting for a tty
echo "Por favor, ingresa tu contraseña para iniciar los servicios:"
sudo -v

echo "Starting Web GUI Backend (FastAPI)..."
cd web_gui/backend
# Install python requirements if missing
sudo /home/andres/docker_open5gs/venv/bin/pip install -r requirements.txt > /dev/null 2>&1
sudo /home/andres/docker_open5gs/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

echo "Starting Web GUI Frontend (React/Vite)..."
cd ../frontend
# Install node modules if missing
npm install > /dev/null 2>&1
npm run dev -- --host &
FRONTEND_PID=$!

echo "====================================================="
echo "✅ Web GUI is running!"
echo "📡 Backend API: http://localhost:8000"
echo "🖥️  Frontend Dashboard: http://localhost:5173"
echo "====================================================="
echo "Press Ctrl+C to stop both servers."

# Trap Ctrl+C to kill both backend and frontend
trap "echo 'Stopping servers...'; kill $BACKEND_PID $FRONTEND_PID; exit" EXIT INT TERM
wait
