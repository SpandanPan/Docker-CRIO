# Install Docker Desktop on Windows (WSL 2)

Official guide: https://docs.docker.com/desktop/setup/install/windows-install/

1. Confirm current Windows and virtualization prerequisites on Docker's official page.
2. Open PowerShell as Administrator:
   ```powershell
   wsl --install
   wsl --update
   wsl --status
   ```
3. Restart if requested.
4. Download/install Docker Desktop and use the WSL 2 backend.
5. Start Docker Desktop; enable WSL integration for the Ubuntu distro in Settings.
6. Open Ubuntu/WSL terminal:
   ```bash
   docker --version
   docker version
   docker run --rm hello-world
   ```
If Docker is not found inside WSL, enable integration for that distro, then reopen the terminal.
