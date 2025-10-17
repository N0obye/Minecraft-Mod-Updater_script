Minecraft Mod Updater

A simple and powerful command-line tool to automatically check for and update your Minecraft mods from Modrinth for both Fabric and Forge.

Overview

This tool is designed to simplify the process of keeping your Minecraft mods up to date. It reads a list of mods from a configuration file, checks Modrinth for the latest compatible versions, and automatically downloads and installs them for you. It's perfect for anyone who wants to spend more time playing and less time managing mod files.

Features

Automatic Path Detection: On the first run, the script automatically finds your .minecraft folder and creates a config.json file for you.

Smart Configuration: All settings are controlled via a simple config.json file. You can easily set your Minecraft version, mod loader, and the list of mods to update.

Automatic Backups: Before updating a mod, the old .jar file is automatically backed up into a mod_backups folder, so you can easily revert any changes.

Standalone Executable: The script is compiled into a single .exe file that runs on Windows without needing Python or any other dependencies.

Self-Correcting Path: If the path to your mods folder in config.json is incorrect or missing, the script will attempt to auto-detect the correct path and update the file for you.

How to Use

First Run:

Place mod_updater.exe in a new folder.

Double-click it. The program will detect that config.json is missing and create one for you with your Minecraft mods path already filled in.

Configure config.json:

Open the newly created config.json file with a text editor like Notepad.

Set your desired minecraft_version and mod_loader (e.g., "fabric" or "forge").

Add your mods to the "mods" list. You will need to find the id_or_slug and file_pattern for each mod (see the configuration details below).

Update Your Mods:

Double-click mod_updater.exe again.

The script will now read your configuration and check each of your mods for updates. A console window will show the progress.

When it's finished, the window will say "Update check complete." and wait for you to press Enter before closing.

Configuration (config.json)

This file is the control panel for the updater. Here is a breakdown of each setting, with examples for both Fabric and Forge mods.

{
  "minecraft_version": "1.21.10",
  "mod_loader": "forge",
  "mods_directory": "C:/Users/YourName/AppData/Roaming/.minecraft/mods",
  "mods": [
    {
      "name": "Just Enough Items (JEI)",
      "id_or_slug": "jei",
      "source": "modrinth",
      "file_pattern": "jei-"
    },
    {
      "name": "Sodium (Fabric Only)",
      "id_or_slug": "sodium",
      "source": "modrinth",
      "file_pattern": "sodium-fabric"
    }
  ]
}


"minecraft_version": The version of Minecraft you are playing (e.g., "1.21.10"). The script will only look for mods compatible with this version.

"mod_loader": Your mod loader, either "fabric" or "forge". Make sure this matches the mods you are using!

"mods_directory": The full path to your Minecraft mods folder. This is usually detected automatically.

"mods": An array of objects, where each object represents a mod you want to update.

"name": A friendly name for the mod (you can choose this yourself).

"id_or_slug": The unique project ID from the Modrinth URL. For https://modrinth.com/mod/jei, the slug is "jei".

"source": Currently, only "modrinth" is supported.

"file_pattern": The unique, unchanging start of the mod's .jar filename. This is case-sensitive!

Fabric Example: For sodium-fabric-mc1.21-0.5.8.jar, the pattern is "sodium-fabric".

Forge Example: For jei-1.21-forge-17.3.0.5.jar, a good pattern would be "jei-".

Troubleshooting

"Mod file not found for...": This means the file_pattern in your config.json does not match the start of the mod's filename in your mods folder. Double-check the .jar file's name and make sure the pattern is exact (including capitalization).

"No compatible versions found.": This usually means Modrinth has no files for that mod that match both the minecraft_version and mod_loader you have set in your config.json. Check the mod's page on Modrinth to see what versions are available.

"Error: Your 'config.json' file is formatted incorrectly...": This indicates a syntax error in your JSON file, like a missing comma or quote. You can use an online JSON validator to find the mistake.
