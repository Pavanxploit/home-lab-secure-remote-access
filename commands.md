# Commands Cheat Sheet

Use placeholders in public documentation:

```text
HOME_USER = your Linux username
HOME_SERVER_IP = 192.168.1.30
RASPBERRY_PI_IP = 192.168.1.40
NAS_IP = 192.168.1.20
WINDOWS_PC_IP = 192.168.1.50
ANDROID_TERMUX_IP = 192.168.1.60
TERMUX_USERNAME = TERMUX_USER
VPN_SUBNET = 10.8.0.0/24
HOME_LAN_SUBNET = 192.168.1.0/24
```

## Linux SSH Server

```bash
sudo apt update
sudo apt install openssh-server
sudo systemctl enable --now ssh
sudo systemctl status ssh
hostname -I
ip addr
```

Connect from laptop:

```bash
ssh HOME_USER@HOME_SERVER_IP
```

## Raspberry Pi SSH

```bash
sudo raspi-config
sudo systemctl enable --now ssh
hostname -I
ssh pi@RASPBERRY_PI_IP
```

## Windows OpenSSH Server

PowerShell as Administrator:

```powershell
Get-WindowsCapability -Online | Where-Object Name -like 'OpenSSH*'
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
Start-Service sshd
Set-Service -Name sshd -StartupType Automatic
Get-Service sshd
```

Connect:

```bash
ssh WINDOWS_USER@WINDOWS_PC_IP
```

## Android Termux Optional SSH Device

```bash
pkg update && pkg upgrade
pkg install openssh
passwd
sshd
whoami
ip addr show wlan0
termux-setup-storage
termux-wake-lock
```

Connect:

```bash
ssh -p 8022 TERMUX_USERNAME@ANDROID_TERMUX_IP
```

Stop:

```bash
pkill sshd
termux-wake-unlock
```

## Same Wi-Fi SSH

```bash
ssh HOME_USER@192.168.1.30
ssh pi@192.168.1.40
ssh NAS_USER@192.168.1.20
ssh WINDOWS_USER@192.168.1.50
ssh -p 8022 TERMUX_USERNAME@192.168.1.60
```

## VPN First, Then SSH

1. Connect VPN client on the remote laptop.
2. Confirm VPN is connected.
3. SSH to home LAN devices:

```bash
ssh HOME_USER@192.168.1.30
ssh pi@192.168.1.40
ssh NAS_USER@192.168.1.20
```

## SCP File Transfer

Copy file from laptop to Linux home server:

```bash
scp file.txt HOME_USER@192.168.1.30:/home/HOME_USER/
```

Copy folder from home server to laptop:

```bash
scp -r HOME_USER@192.168.1.30:/home/HOME_USER/lab-notes .
```

Copy from laptop to Raspberry Pi:

```bash
scp file.txt pi@192.168.1.40:/home/pi/
```

Copy from Android Termux to laptop:

```bash
scp -P 8022 -r TERMUX_USERNAME@192.168.1.60:~/storage/pictures/bikes .
```

Important:

```text
ssh uses -p for port.
scp uses -P for port.
```

## SSH Key Setup

Create key on laptop:

```bash
ssh-keygen -t ed25519 -C "home-lab-key"
```

Copy key to Linux device:

```bash
ssh-copy-id HOME_USER@192.168.1.30
```

Test:

```bash
ssh HOME_USER@192.168.1.30
```

## Tailscale on Linux

```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
tailscale status
tailscale ip
```

## Tailscale Subnet Router

On an always-on Linux device inside home LAN:

```bash
sudo tailscale up --advertise-routes=192.168.1.0/24
```

Approve the route in the Tailscale admin console.

Check:

```bash
tailscale status
tailscale ping DEVICE_TAILSCALE_IP
```

## Network Checks

Linux:

```bash
ip addr
ip route
ping 192.168.1.30
traceroute 192.168.1.30
nslookup example.com
```

Windows:

```powershell
ipconfig
route print
ping 192.168.1.30
tracert 192.168.1.30
nslookup example.com
```

## GitHub Push

```bash
git init
git add .
git commit -m "Add home lab SSH and VPN remote access writeup"
git branch -M main
git remote add origin https://github.com/GITHUB_USERNAME/home-lab-secure-remote-access.git
git push -u origin main
```
