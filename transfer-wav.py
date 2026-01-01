#!/usr/bin/env python3

# Scans a mounted USB drive for .wav files and uploads them to an SMB share.
# Prompts for required passwords at runtime; no credentials are stored.
import ctypes
import itertools
import os
import string
import platform
from pathlib import Path
import re
from smbclient import mkdir, register_session, open_file
from smbclient.path import exists
import shutil
import getpass

# This Function was taken from github
# https://stackoverflow.com/questions/4188326/in-python-how-do-i-check-if-a-drive-exists-w-o-throwing-an-error-for-removable
def get_available_drives():
    if 'Windows' not in platform.system():
        return []
    drive_bitmask = ctypes.cdll.kernel32.GetLogicalDrives()
    return list(itertools.compress(string.ascii_uppercase,
               map(lambda x:ord(x) - ord('0'), bin(drive_bitmask)[:1:-1])))

# Chatgpt made this lmao
def walk_drive(drive_path):
    file_list = []
    for path in Path(drive_path).rglob("*"):
        if path.is_file():
            file_list.append(str(path))
    return file_list

def main():
    
    # Get Existing Drives
    drive_list = get_available_drives()

    print("Available Drives: {}".format(drive_list))

    # NOTE: Take user input and get the Drive Name
    # Currently default it to E drive
    voice_recorder_drive = input("Voice Recorder Drive Letter: ")

    # Try to read through the drive
    full_file_list = walk_drive("{}:/".format(voice_recorder_drive))

    # Connect to SMB
    smb_user = input("SMB username: ")
    smb_pass = getpass.getpass("SMB password: ")

    register_session("truenas.local", username=smb_user, password=smb_pass)
    
    # Ensure the last 4 characters are .wav    
    for path in full_file_list:
        if (path.endswith(".WAV")):
            # Strip the file name to copy it 1 for 1 over to the SMB share
            file_name = re.findall("[0-9]{8}.*", path)[0]

            # Check if the folder exists or not then make it if not
            new_folder_name = re.findall("[0-9]{8}", path)[0]

            # Make the New directory unless it already exists
            new_dir_path = r"\\truenas.local\TACO_BELL\records\{}".format(new_folder_name)

            if not exists(new_dir_path):
                mkdir(new_dir_path)

            # Main Part Copy those files to the correct folder if they dont already exist there
            new_file_path = r"{}\{}".format(new_dir_path, file_name)

            if not exists(new_file_path):
                with open(path, "rb") as src:
                    with open_file(new_file_path, "wb") as dst:
                        shutil.copyfileobj(src, dst)

if __name__ == "__main__":
    main()
