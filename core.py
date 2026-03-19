import os
import ctypes
import json
import logging
import psutil
from hard_whitelist import HARD_WHITELIST

USER_WHITELIST_PATH = "user_whitelist.json"
BATCH_KILL_LIST_PATH = "batch_kill_list.json"

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def load_user_whitelist():
    if not os.path.exists(USER_WHITELIST_PATH):
        return set()
    try:
        with open(USER_WHITELIST_PATH, "r") as f:
            data = json.load(f)
            return set(data.get("whitelist", []))
    except Exception as e:
        logging.error(f"Error loading user whitelist: {e}")
        return set()

def save_user_whitelist(whitelist_set):
    try:
        with open(USER_WHITELIST_PATH, "w") as f:
            json.dump({"whitelist": list(whitelist_set)}, f, indent=4)
    except Exception as e:
        logging.error(f"Error saving user whitelist: {e}")

def add_to_whitelist(process_name):
    wl = load_user_whitelist()
    wl.add(process_name.lower())
    save_user_whitelist(wl)

def remove_from_whitelist(process_name):
    wl = load_user_whitelist()
    if process_name.lower() in wl:
        wl.remove(process_name.lower())
        save_user_whitelist(wl)

def load_batch_kill_list():
    if not os.path.exists(BATCH_KILL_LIST_PATH):
        return set()
    try:
        with open(BATCH_KILL_LIST_PATH, "r") as f:
            data = json.load(f)
            return set(data.get("batch_list", []))
    except Exception as e:
        logging.error(f"Error loading batch kill list: {e}")
        return set()

def save_batch_kill_list(kill_set):
    try:
        with open(BATCH_KILL_LIST_PATH, "w") as f:
            json.dump({"batch_list": list(kill_set)}, f, indent=4)
    except Exception as e:
        logging.error(f"Error saving batch kill list: {e}")

def add_to_batch_kill_list(process_name):
    bkl = load_batch_kill_list()
    bkl.add(process_name.lower())
    save_batch_kill_list(bkl)

def remove_from_batch_kill_list(process_name):
    bkl = load_batch_kill_list()
    if process_name.lower() in bkl:
        bkl.remove(process_name.lower())
        save_batch_kill_list(bkl)

def get_running_processes():
    processes = []
    user_wl = load_user_whitelist()
    
    for proc in psutil.process_iter(['pid', 'name', 'exe']):
        try:
            info = proc.info
            name = info.get('name')
            if not name:
                continue
            
            # Skip hard whitelisted
            if name.lower() in [w.lower() for w in HARD_WHITELIST]:
                continue
                
            processes.append({
                "pid": info['pid'],
                "name": name,
                "exe": info.get('exe', ''),
                "whitelisted": name.lower() in user_wl
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
            
    return processes

def get_unique_processes():
    processes = get_running_processes()
    unique_procs = {}
    for p in processes:
        name = p['name']
        if name not in unique_procs:
            unique_procs[name] = {
                "name": name,
                "exe": p['exe'],
                "whitelisted": p['whitelisted'],
                "pids": [p['pid']]
            }
        else:
            unique_procs[name]["pids"].append(p['pid'])
    
    # Sort alphabetically
    return sorted(list(unique_procs.values()), key=lambda x: x['name'].lower())

def kill_process_by_name(process_name):
    # Security check
    if process_name.lower() in [w.lower() for w in HARD_WHITELIST]:
        raise PermissionError(f"System Protection: Cannot kill hard-whitelisted process {process_name}")
        
    killed_count = 0
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            if proc.info['name'] and proc.info['name'].lower() == process_name.lower():
                proc.kill()
                killed_count += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess) as e:
            logging.error(f"Error killing {process_name} (PID {proc.info['pid']}): {e}")
            
    return killed_count

def execute_batch_kill():
    """Kills all running instances of processes in the batch kill list"""
    bkl = load_batch_kill_list()
    hard_wl = [w.lower() for w in HARD_WHITELIST]
    
    total_killed = 0
    safe_targets = [p for p in bkl if p not in hard_wl]
    
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            name = proc.info.get('name')
            if name and name.lower() in safe_targets:
                proc.kill()
                total_killed += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
            
    return total_killed
