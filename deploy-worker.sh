#!/bin/bash
# Deploy latest code to DigitalOcean worker
echo "Deploying to worker..."
ssh root@152.42.207.55 "cd /opt/1nexio && git pull && systemctl restart 1nexio-worker && echo 'Worker restarted'"
echo "Done!"
