#!/bin/sh
cd /home/whateveryousayman/free-thought/riemann-footprint/src/lean || exit 1
exec lake env lean "$@"
