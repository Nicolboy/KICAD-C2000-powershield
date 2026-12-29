#!/bin/bash
cd "$(dirname "$0")" && MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*' /c/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe /nologo /nowarn:219,414 /o+ /platform:x64 /out:routeur.exe routeur.cs
