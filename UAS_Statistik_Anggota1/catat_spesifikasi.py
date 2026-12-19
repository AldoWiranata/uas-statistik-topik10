"""
catat_spesifikasi.py
Mencatat spesifikasi hardware dan software untuk laporan benchmarking.
Hasil disimpan ke: results/spesifikasi_sistem.txt
"""
import platform
import subprocess
import sys
from datetime import datetime

import numpy
import pandas
import pyarrow


def jalankan_powershell(perintah):
    """Menjalankan perintah PowerShell dan mengembalikan hasilnya sebagai teks."""
    hasil = subprocess.run(
        ["powershell", "-NoProfile", "-Command", perintah],
        capture_output=True, text=True
    )
    return hasil.stdout.strip() or hasil.stderr.strip()


baris = []
baris.append("SPESIFIKASI LINGKUNGAN UJI - TOPIK 10")
baris.append("Waktu pencatatan: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
baris.append("")

baris.append("[PERANGKAT]")
baris.append(jalankan_powershell(
    "Get-CimInstance Win32_ComputerSystem | "
    "Select-Object Manufacturer,Model | Format-List | Out-String"))

baris.append("[CPU]")
baris.append(jalankan_powershell(
    "Get-CimInstance Win32_Processor | "
    "Select-Object Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed | "
    "Format-List | Out-String"))

baris.append("[RAM (GB)]")
baris.append(jalankan_powershell(
    "[math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB,2)"))
baris.append("")

baris.append("[PENYIMPANAN]")
baris.append(jalankan_powershell(
    "Get-PhysicalDisk | Select-Object FriendlyName,MediaType,"
    "@{n='UkuranGB';e={[math]::Round($_.Size/1GB)}} | Format-Table -AutoSize | Out-String"))

baris.append("[SISTEM OPERASI]")
baris.append(jalankan_powershell(
    "Get-CimInstance Win32_OperatingSystem | "
    "Select-Object Caption,Version,BuildNumber | Format-List | Out-String"))

baris.append("[POWER PLAN AKTIF]")
baris.append(jalankan_powershell("powercfg /getactivescheme"))
baris.append("")

baris.append("[SOFTWARE]")
baris.append("Python   : " + sys.version)
baris.append("Platform : " + platform.platform())
baris.append("pandas   : " + pandas.__version__)
baris.append("numpy    : " + numpy.__version__)
baris.append("pyarrow  : " + pyarrow.__version__)

teks = "\n".join(baris)
print(teks)

with open("results/spesifikasi_sistem.txt", "w", encoding="utf-8") as f:
    f.write(teks)

print("\n>>> Tersimpan di results/spesifikasi_sistem.txt")