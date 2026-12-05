#!/bin/bash
# reconstrói o dist e sobe o servidor local de teste de novo (o dist é recriado a cada build)
python3 /home/claude/build/montar.py /home/claude/pkg/reviso /home/claude/build/dist >/dev/null
pkill -f "http.server 8765" 2>/dev/null; sleep 0.3
nohup python3 -m http.server 8765 --directory /home/claude/build/dist >/dev/null 2>&1 &
sleep 0.8; echo pronto
