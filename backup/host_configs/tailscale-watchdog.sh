#!/bin/bash

# Exit silently if there is no physical internet connection
if ! ping -c 2 1.1.1.1 > /dev/null 2>&1; then
    exit 0
fi

# Restore Tailscale if stopped or tunnel is unresponsive
if tailscale status | grep -q 'Stopped' || ! ping -c 2 100.100.100.100 > /dev/null 2>&1; then
    tailscale up --accept-routes --advertise-routes=10.0.100.0/24 --netfilter-mode=off --snat-subnet-routes=false --ssh
fi
