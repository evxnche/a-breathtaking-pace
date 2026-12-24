#!/bin/bash
# vm.sh run "command"  |  vm.sh put local remote  |  vm.sh get remote local
H="$(cd "$(dirname "$0")" && pwd)"; IP=$(cat "$H/ip.txt"); O="-i $H/key -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -o ConnectTimeout=15 -o ServerAliveInterval=20"
case "$1" in run) ssh $O film@$IP "$2";; put) scp -q -r $O "$2" film@$IP:"$3";; get) scp -q -r $O film@$IP:"$2" "$3";; esac
