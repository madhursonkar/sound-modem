import shutil
import subprocess
import time

def commands (rec_file) :
    if shutil.which("parecord") :
        return ["parecord", "--rate=48000", "--channels=1", "--file-format=wav", rec_file], ["paplay"]
    return ["pw-record", "--rate", "48000", "--channels", "1", rec_file], ["pw-play"]

def play_and_record (play_file, rec_file) :
    rec_cmd, play_cmd = commands(rec_file)
    rec = subprocess.Popen(rec_cmd)
    time.sleep(0.5)
    subprocess.run(play_cmd + [play_file])
    time.sleep(1.0)
    rec.terminate()
    rec.wait()

def record (rec_file, seconds) :
    rec_cmd, play_cmd = commands(rec_file)
    rec = subprocess.Popen(rec_cmd)
    time.sleep(seconds)
    rec.terminate()
    rec.wait()