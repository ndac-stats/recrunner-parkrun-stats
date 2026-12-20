# Updating this Project

Due to parkrun's anti-bot measures, running the scripts via GitHub Actions was not viable (requesting websites return 405 and a page requiring human verification). Instead, the script can be run on a local device, and results pushed to the repository. This guide has been written assuming the installation and use of [`uv`](https://docs.astral.sh/uv/).  
```bash
# Windows
./scripts/update-results.bat

# Linux
./scripts/update-results.sh
```