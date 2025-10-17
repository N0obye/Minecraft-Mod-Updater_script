import os
import sys
import json
import hashlib
import requests
import shutil
from pathlib import Path

# --- Determine the application's true path ---
if getattr(sys, 'frozen', False):
    application_path = os.path.dirname(sys.executable)
else:
    try:
        application_path = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        application_path = os.path.abspath('.')

# --- Configuration ---
CONFIG_FILE_NAME = "config.json"
CONFIG_FILE_PATH = os.path.join(application_path, CONFIG_FILE_NAME)
BACKUP_DIR_NAME = "mod_backups"
BACKUP_DIR_PATH = os.path.join(application_path, BACKUP_DIR_NAME)

# --- API Endpoints ---
MODRINTH_API_BASE = "https://api.modrinth.com/v2"
USER_AGENT = "MinecraftModUpdater/1.0 (your-email@example.com)"


def get_default_minecraft_path():
    """Detects the default Minecraft path based on the OS."""
    if sys.platform == "win32":
        appdata = os.getenv("APPDATA")
        if appdata:
            return os.path.join(appdata, ".minecraft")
    elif sys.platform == "darwin":  # macOS
        return os.path.expanduser("~/Library/Application Support/minecraft")
    else:  # Linux and other Unix-like OS
        return os.path.expanduser("~/.minecraft")
    return None


def get_modrinth_mod_updates(mod_slug, current_file_hash, minecraft_version, mod_loader):
    """Checks for updates for a single Modrinth mod."""
    try:
        headers = {"User-Agent": USER_AGENT}
        url = f"{MODRINTH_API_BASE}/project/{mod_slug}/version"
        params = {
            "loaders": json.dumps([mod_loader]),
            "game_versions": json.dumps([minecraft_version]),
        }
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        versions = response.json()

        if not versions:
            return None, "No compatible versions found."

        latest_version = versions[0]
        latest_file = latest_version["files"][0]
        latest_file_hash = latest_file["hashes"]["sha512"]

        if latest_file_hash.lower() != current_file_hash.lower():
            return latest_file, "New version available."
        else:
            return None, "Mod is up to date."

    except requests.exceptions.RequestException as e:
        return None, f"Error checking Modrinth: {e}"
    except (KeyError, IndexError) as e:
        return None, f"Error parsing Modrinth API response: {e}"


def get_file_hash(filepath, hash_algo="sha512"):
    if not os.path.exists(filepath):
        return ""
    h = hashlib.new(hash_algo)
    with open(filepath, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

def download_file(url, directory, filename):
    filepath = os.path.join(directory, filename)
    try:
        with requests.get(url, stream=True) as r:
            r.raise_for_status()
            with open(filepath, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
            return filepath, None
    except requests.exceptions.RequestException as e:
        return None, f"Failed to download {url}: {e}"


def backup_mod(filepath):
    """Creates a backup of a mod file."""
    if not os.path.exists(filepath):
        return
    if not os.path.exists(BACKUP_DIR_PATH):
        os.makedirs(BACKUP_DIR_PATH)
    
    backup_path = os.path.join(BACKUP_DIR_PATH, os.path.basename(filepath))
    shutil.copy2(filepath, backup_path)
    print(f"Backed up '{os.path.basename(filepath)}' to '{BACKUP_DIR_NAME}'")


def update_mods(mods_directory, mods_to_update, minecraft_version, mod_loader):
    """Main function to update all configured mods."""
    mods_dir = Path(mods_directory)
    if not mods_dir.is_dir():
        print(f"Error: Minecraft mods directory not found at '{mods_dir}'")
        return

    for mod in mods_to_update:
        print(f"\n--- Checking '{mod['name']}' ---")
        mod_files = list(mods_dir.glob(f"{mod['file_pattern']}*.jar"))
        if not mod_files:
            print(f"Mod file not found for '{mod['name']}'. Skipping.")
            continue
        
        mod_filepath = mod_files[0]
        current_hash = get_file_hash(mod_filepath, "sha512")
        if not current_hash:
             current_hash = get_file_hash(mod_filepath, "sha1")
        
        latest_file_info, status_message = get_modrinth_mod_updates(
            mod["id_or_slug"], current_hash, minecraft_version, mod_loader
        )
        print(status_message)

        if latest_file_info:
            download_url = latest_file_info.get("url")
            new_filename = latest_file_info.get("filename")

            if not download_url or not new_filename:
                print("Could not get download URL or filename from API response.")
                continue

            print(f"Downloading new version: {new_filename}")
            downloaded_path, error = download_file(download_url, str(mods_dir), new_filename)

            if error:
                print(error)
            else:
                backup_mod(mod_filepath)
                os.remove(mod_filepath)
                print(f"Successfully updated '{mod['name']}'")


if __name__ == "__main__":
    # If config file doesn't exist, create a default one with auto-detected path
    if not os.path.exists(CONFIG_FILE_PATH):
        print(f"Configuration file '{CONFIG_FILE_NAME}' not found.")
        default_mc_path = get_default_minecraft_path()
        if default_mc_path:
            mods_dir = os.path.join(default_mc_path, "mods")
            print("Attempting to create a default configuration for you...")
            default_config = {
                "minecraft_version": "1.21.10",
                "mod_loader": "fabric",
                "mods_directory": mods_dir.replace("\\", "/"),
                "mods": [
                    {
                        "name": "Example Mod (e.g., Sodium)",
                        "id_or_slug": "sodium",
                        "source": "modrinth",
                        "file_pattern": "sodium-fabric"
                    }
                ]
            }
            with open(CONFIG_FILE_PATH, "w") as f:
                json.dump(default_config, f, indent=2)
            print(f"Successfully created '{CONFIG_FILE_NAME}'.")
            print("Please open this file to add your mods, then run this program again.")
        else:
            print("Could not auto-detect your Minecraft path. Please create 'config.json' manually.")
        
        input("Press Enter to exit...")
        sys.exit()

    # Load configuration from the file
    config = None
    try:
        with open(CONFIG_FILE_PATH, "r") as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: Your '{CONFIG_FILE_NAME}' file is formatted incorrectly: {e}")
        input("Press Enter to exit...")
        sys.exit()

    # --- Auto-correct the mods_directory path if it's missing or invalid ---
    config_updated = False
    detected_mods_path = None
    default_mc_path = get_default_minecraft_path()
    if default_mc_path:
        detected_mods_path = os.path.join(default_mc_path, "mods").replace("\\", "/")

    configured_mods_path = config.get("mods_directory")

    if not configured_mods_path or not os.path.isdir(configured_mods_path):
        if detected_mods_path and os.path.isdir(detected_mods_path):
            print("Mods directory is missing or there is an invalid path. Auto-detecting correct path...")
            config["mods_directory"] = detected_mods_path
            config_updated = True
        else:
            print("\nError: Could not find a valid mods directory.")
            print("Please specify the correct 'mods_directory' path in your config.json file.")
            input("Press Enter to exit...")
            sys.exit()
    
    # If the path was corrected, save the changes back to the config file
    if config_updated:
        print(f"Updating '{CONFIG_FILE_NAME}' with the detected path: {detected_mods_path}")
        try:
            with open(CONFIG_FILE_PATH, "w") as f:
                json.dump(config, f, indent=2)
        except IOError as e:
            print(f"Error: Could not write to '{CONFIG_FILE_NAME}': {e}")
            input("Press Enter to exit...")
            sys.exit()

    # Load all variables from the (potentially updated) config
    try:
        minecraft_version = config["minecraft_version"]
        mod_loader = config["mod_loader"]
        mods_directory = config["mods_directory"]
        mods_to_update = config["mods"]
    except KeyError as e:
        print(f"Error: Your '{CONFIG_FILE_NAME}' file is missing a required key: {e}")
        input("Press Enter to exit...")
        sys.exit()

    print("Minecraft Mod Updater")
    print(f"Minecraft Version: {minecraft_version}")
    print(f"Mod Loader: {mod_loader}")

    update_mods(mods_directory, mods_to_update, minecraft_version, mod_loader)
    
    input("\nUpdate check complete. Press Enter to exit...")

