import subprocess

def scan_network():
    result = subprocess.getoutput("arp -a")
    suspicious = result.count("dynamic")
    return suspicious