#!/bin/bash
cd ~/flash/backend
source .venv/bin/activate
uvicorn flash.api:app --reload &
API=$!
trap "kill $API" EXIT
cd ~/flash/frontend
npm run dev
