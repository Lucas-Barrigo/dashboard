@echo off
title DORA Tunnel
rem Quick tunnel: URL https://*.trycloudflare.com aparece no output (muda a cada arranque)
"C:\Program Files (x86)\cloudflared\cloudflared.exe" tunnel --url http://localhost:5173
