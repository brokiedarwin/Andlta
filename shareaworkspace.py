
import os
import shutil
import time
import hashlib
import threading
import pwd

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

import pwd

apppath = os.path.dirname(os.path.abspath(__file__))

SOURCE = os.path.join(apppath, "workspace")

username = os.environ.get("SUDO_USER")
home = pwd.getpwnam(username).pw_dir if username else os.path.expanduser("~")

DESTINATION = os.path.join(home, ".local/share/waydroid/data/media/0/Delta/Workspace")


sync_lock = threading.RLock()

def file_hash(path):
    if not os.path.isfile(path):
        return None

    h = hashlib.sha256()

    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)

    return h.hexdigest()


def sync_file(src, dst):
    if not os.path.isfile(src):
        return

    os.makedirs(os.path.dirname(dst), exist_ok=True)

    # Don't copy if the contents are already identical
    if os.path.exists(dst):
        if file_hash(src) == file_hash(dst):
            return

    with sync_lock:
        if not os.path.isfile(src):
            return

        shutil.copy2(src, dst)
        if username:
            user = pwd.getpwnam(username)
            os.chown(dst, user.pw_uid, user.pw_gid)
        os.chmod(dst, 0o644)
        print(f"Synced: {src} -> {dst}")

def setup_directory(path):
    os.makedirs(path, exist_ok=True)

    if username:
        user = pwd.getpwnam(username)
        os.chown(path, user.pw_uid, user.pw_gid)

    os.chmod(path, 0o755)
class SyncHandler(FileSystemEventHandler):

    def __init__(self, source, destination):
        self.source = source
        self.destination = destination

    def get_target(self, path):
        relative = os.path.relpath(path, self.source)
        return os.path.join(self.destination, relative)

    def on_created(self, event):
        if event.is_directory:
            setup_directory(self.get_target(event.src_path)) 

        else:
            sync_file(event.src_path, self.get_target(event.src_path))

    def on_modified(self, event):
        if not event.is_directory:
            sync_file(event.src_path, self.get_target(event.src_path))

    def on_deleted(self, event):
        target = self.get_target(event.src_path)

        with sync_lock:
            if event.is_directory:
                shutil.rmtree(target, ignore_errors=True)
            elif os.path.isfile(target):
                os.remove(target)

            print(f"Deleted: {target}")

    def on_moved(self, event):
        old_target = self.get_target(event.src_path)
        new_target = self.get_target(event.dest_path)

        with sync_lock:
            setup_directory(os.path.dirname(new_target))
    
            if event.is_directory:
                if os.path.exists(old_target):
                    shutil.move(old_target, new_target)
            else:
                if os.path.exists(old_target):
                    shutil.move(old_target, new_target)
                else:
                    # Fallback if the old file is already gone
                    sync_file(event.dest_path, new_target)

            print(f"Renamed: {old_target} -> {new_target}")



os.makedirs(SOURCE, exist_ok=True)
os.makedirs(DESTINATION, exist_ok=True)

observer = Observer()

observer.schedule(
    SyncHandler(SOURCE, DESTINATION),
    SOURCE,
    recursive=True
)

observer.schedule(
    SyncHandler(DESTINATION, SOURCE),
    DESTINATION,
    recursive=True
)


def sync_folder(source, destination):
    """Synchronize all existing files and folders."""

    for root, dirs, files in os.walk(source):
        relative = os.path.relpath(root, source)
        target_dir = os.path.join(destination, relative)

        setup_directory(target_dir) 

        for directory in dirs:
            setup_directory(os.path.join(target_dir, directory)) 
        for filename in files:
            src = os.path.join(root, filename)
            dst = os.path.join(target_dir, filename)

            sync_file(src, dst)


def initial_sync():
    print("Starting initial synchronization...")

    with sync_lock:
        sync_folder(SOURCE, DESTINATION)
        sync_folder(DESTINATION, SOURCE)

    print("Initial synchronization finished!")

initial_sync()

observer.start()

print("Two-way sync running!")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    observer.stop()

observer.join()
