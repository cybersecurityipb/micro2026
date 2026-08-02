#!/bin/sh

exec socat TCP-LISTEN:1337,reuseaddr,fork EXEC:"/home/ctf/run.sh",pty,raw,echo=0,stderr
