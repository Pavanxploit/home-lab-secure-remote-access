# Secure Remote Access to Home Lab Devices Using SSH and VPN

**Author:** pavan-kumar  
**Project type:** Beginner cybersecurity and networking report  
**Goal:** Learn how to access home devices securely from anywhere using SSH and VPN  
**Audience:** Beginner cybersecurity students, Linux learners, home lab builders, and networking beginners  
**Warning:** Use this only on devices you own or systems where you have permission.

## Table of Contents

1. Introduction
2. Lab Goal
3. Lab Setup
4. SSH vs VPN: The Core Difference
5. Access Method 1: SSH to Each Home Device
6. Access Method 2: VPN Into the Home Network
7. Access Method 3: Tailscale on Each Device
8. Access Method 4: Tailscale Subnet Router
9. Private IP vs Public IP
10. NAT in a Home Network
11. CGNAT and Why Port Forwarding May Fail
12. Router VPN Server vs Router VPN Client
13. How Packets Flow Through a Home VPN
14. Choosing the Right Method
15. Commands Cheat Sheet
16. Troubleshooting
17. Security Best Practices
18. Screenshot Placeholders
19. GitHub Repository Structure
20. Conclusion
21. References

## 1. Introduction

This report explains how to build a beginner-friendly secure remote access home lab.

The goal is to access devices inside a home network from outside, such as from college Wi-Fi, mobile data, a friend's network, or travel internet. The home devices may include:

- A Linux laptop
- A Windows PC with OpenSSH enabled
- A Raspberry Pi
- A NAS
- A Proxmox server
- A router admin page
- An Android phone running Termux, if you choose to include it
- Any other authorized lab machine

The main learning path is:

```text
Same Wi-Fi access -> SSH basics -> private IP and ports -> NAT -> VPN -> remote home lab access
```

The most important lesson:

```text
SSH gives secure access to one device.
VPN gives secure access to a network.
```

### Deep Visual Overview

The following two visuals explain the two core ideas in depth.

![SSH Connection Deep Visual](assets/visuals/ssh-connection-deep-visual.png)

![VPN Remote Access Deep Visual](assets/visuals/vpn-remote-access-deep-visual.png)

Once VPN is connected, the remote laptop behaves like it is inside the home network. Then it can SSH into different home devices using their private LAN IP addresses.

## 2. Lab Goal

The project goal is to create a safe remote access design:

```text
Remote laptop
  -> encrypted VPN tunnel
  -> home router or VPN server
  -> home LAN
  -> SSH/RDP/HTTP access to internal devices
```

This avoids exposing every device directly to the public internet.

The report also explains a second model:

```text
Remote laptop
  -> SSH directly to one device
```

This is useful on the same Wi-Fi, but it is not recommended to expose directly to the internet for beginners.

## 3. Lab Setup

Example home lab:

| Component | Example Placeholder | Purpose |
|---|---|---|
| Home router | `ROUTER_LAN_IP = 192.168.1.1` | Connects home devices and performs NAT |
| Home LAN subnet | `HOME_LAN_SUBNET = 192.168.1.0/24` | Private network used inside home |
| Linux server | `HOME_SERVER_IP = 192.168.1.30` | SSH target and lab server |
| Raspberry Pi | `RASPBERRY_PI_IP = 192.168.1.40` | Lightweight always-on SSH device |
| NAS | `NAS_IP = 192.168.1.20` | File server or backup device |
| Windows PC | `WINDOWS_PC_IP = 192.168.1.50` | Optional OpenSSH/RDP target |
| VPN subnet | `VPN_SUBNET = 10.8.0.0/24` | Private tunnel network for VPN clients |
| Remote laptop | `VPN_CLIENT_IP = 10.8.0.2` | Device connecting from outside |

Possible VPN server locations:

- Home router with WireGuard/OpenVPN support
- Raspberry Pi running WireGuard
- Mini PC running Linux
- Firewall appliance such as pfSense or OpenWrt
- Tailscale subnet router inside the home network

## 4. SSH vs VPN: The Core Difference

### What Is SSH?

SSH means Secure Shell. It is used to securely log in to another machine and run terminal commands.

Example:

```bash
ssh HOME_USER@HOME_SERVER_IP
```

SSH gives terminal access. It does not give full GUI access like AnyDesk or RDP.

SSH is best for:

- Running commands
- Managing Linux servers
- Copying files using SCP or SFTP
- Checking logs
- Updating packages
- Restarting services

### What Is VPN?

VPN means Virtual Private Network. It creates an encrypted tunnel from your remote device into another private network.

After VPN connection, your laptop can reach internal home IPs like:

```text
192.168.1.20
192.168.1.30
192.168.1.40
```

VPN is best for:

- Accessing many home devices
- Reaching router admin pages privately
- Using SSH, RDP, web dashboards, NAS panels, and lab services
- Avoiding public exposure of internal devices

### Simple Difference

| Topic | SSH | VPN |
|---|---|---|
| Main purpose | Access one device securely | Access a private network securely |
| Example | SSH into Raspberry Pi | Join home LAN from outside |
| Scope | One service/device at a time | Many internal services/devices |
| Common use | Terminal administration | Remote home lab access |
| Beginner-safe remote design | Use after VPN | Use to enter home network |

Memory line:

```text
SSH = secure door into one room.
VPN = secure gate into the whole house network.
```

## 5. Access Method 1: SSH to Each Home Device

Every device you want to SSH into must run an SSH server.

For example:

| Device | Needs SSH Server? | Example SSH Command |
|---|---|---|
| Linux server | Yes | `ssh HOME_USER@192.168.1.30` |
| Raspberry Pi | Yes | `ssh pi@192.168.1.40` |
| NAS | Only if NAS supports SSH | `ssh NAS_USER@192.168.1.20` |
| Windows PC | Only if OpenSSH Server is enabled | `ssh WINDOWS_USER@192.168.1.50` |
| Android Termux | Yes, Termux `sshd` | `ssh -p 8022 TERMUX_USERNAME@192.168.1.60` |

If a device does not run an SSH server, SSH will not work.

Example:

```text
Laptop -> SSH -> Raspberry Pi
Laptop -> SSH -> Linux server
Laptop -> SSH -> NAS
```

Each connection is separate. Each device has its own username, password or SSH key, logs, firewall rules, and permissions.

### Same Wi-Fi SSH

When the laptop and device are on the same Wi-Fi:

![Same Wi-Fi SSH](assets/diagrams/same-wifi-ssh.png)

```bash
ssh HOME_USER@192.168.1.30
```

For Termux only:

```bash
ssh -p 8022 TERMUX_USERNAME@ANDROID_TERMUX_IP
```

Termux uses port `8022` because Android apps usually cannot bind to privileged ports below `1024` without root/system privileges.

### Why Port Numbers Matter

```text
IP address = which device
Port number = which service on that device
```

Examples:

| Service | Common Port |
|---|---:|
| SSH on Linux | `22` |
| SSH in Termux | `8022` |
| HTTP | `80` |
| HTTPS | `443` |
| RDP | `3389` |
| WireGuard | usually `51820/UDP` |
| OpenVPN | often `1194/UDP` |

## 6. Access Method 2: VPN Into the Home Network

This is the main recommended beginner design.

Instead of exposing every home device to the internet, expose only a VPN server.

![Home Router VPN](assets/diagrams/home-router-vpn.png)

Flow:

```text
Remote laptop
  -> VPN tunnel
  -> home router/VPN server
  -> home LAN
  -> SSH to internal devices
```

After VPN connection:

```bash
ssh HOME_USER@192.168.1.30
ssh pi@192.168.1.40
ssh NAS_USER@192.168.1.20
```

The VPN does not automatically log you into devices. It only gives network reachability. You still need SSH/RDP/web login credentials for each internal device.

Important:

```text
VPN gets you into the home network.
SSH gets you into a specific home device.
```

### Home Router VPN Server

Some routers support VPN server features such as:

- WireGuard server
- OpenVPN server
- IPsec server
- L2TP/IPsec server

When enabled, the router accepts VPN connections from your remote laptop.

Typical flow:

```text
Laptop on outside network
  -> public internet
  -> home router public IP or DDNS name
  -> router VPN server
  -> home LAN devices
```

Use placeholders in documentation:

```text
HOME_DDNS_NAME = your-home.example.net
VPN_PORT = 51820/UDP
HOME_LAN_SUBNET = 192.168.1.0/24
VPN_SUBNET = 10.8.0.0/24
```

## 7. Access Method 3: Tailscale on Each Device

Tailscale is useful when you want easy remote access without manual router port forwarding.

Install Tailscale on:

- Laptop
- Linux server
- Raspberry Pi
- NAS, if supported
- Android phone
- Other supported devices

Each device gets a Tailscale IP like:

```text
100.x.x.x
```

Then connect directly:

```bash
ssh HOME_USER@TAILSCALE_HOME_SERVER_IP
ssh pi@TAILSCALE_PI_IP
```

This is easy because you do not need to expose SSH to the public internet.

But every device you want to access this way must either:

- Run Tailscale itself, or
- Be reachable through a Tailscale subnet router

## 8. Access Method 4: Tailscale Subnet Router

Some devices cannot run Tailscale. Examples:

- Router admin page
- Printer
- Smart TV
- Some NAS models
- IoT devices
- Old lab machines

For these, you can run Tailscale on one always-on device inside the home network and advertise the home subnet.

Example:

```text
Raspberry Pi inside home LAN
  -> runs Tailscale
  -> advertises 192.168.1.0/24
```

![Tailscale Subnet Router](assets/diagrams/tailscale-subnet-router.png)

Then your remote laptop joins Tailscale and can reach home LAN IPs through that subnet router.

Concept:

```text
Remote laptop -> Tailscale -> Raspberry Pi subnet router -> Home LAN device
```

Example commands on a Linux subnet router:

```bash
sudo tailscale up --advertise-routes=192.168.1.0/24
```

Then approve the route in the Tailscale admin console.

On Linux, subnet routing also requires IP forwarding. Exact commands depend on distribution and firewall setup, so follow official docs for your platform.

## 9. Private IP vs Public IP

Private IP addresses are used inside local networks. They are not directly reachable from the public internet.

Common private ranges:

```text
10.0.0.0/8
172.16.0.0/12
192.168.0.0/16
```

Example:

```text
Your home server: 192.168.1.30
Your friend's laptop at their home: 192.168.1.30
```

Both can use the same private IP because they are in different private networks.

Public IP addresses are internet-facing. A public IP can represent:

- One home router
- Many home devices behind NAT
- One VPN server
- Many websites behind a load balancer
- Many ISP customers behind CGNAT
- Many VPN users behind a provider gateway

Memory line:

```text
Private IP = local identity inside a network.
Public IP = internet-facing identity.
```

## 10. NAT in a Home Network

NAT means Network Address Translation.

![NAT Home Network](assets/diagrams/nat-home-network.png)

At home:

```text
Phone: 192.168.1.60
Laptop: 192.168.1.70
Server: 192.168.1.30
Router LAN IP: 192.168.1.1
Router public IP: ISP-assigned public IP
```

When a home device opens a website:

```text
Server private IP -> Router NAT -> Public internet
```

The website sees the router public IP, not the server private IP.

### NAT Port Mapping Example

```text
192.168.1.30:50544 -> youtube.com:443
Router changes it to PUBLIC_IP:62001 -> youtube.com:443
Reply returns to PUBLIC_IP:62001
Router maps it back to 192.168.1.30:50544
```

This mapping is why outgoing connections work easily.

Incoming connections from the internet are different. The router does not know which internal device should receive a random incoming packet unless you configure port forwarding or a VPN server.

## 11. CGNAT and Why Port Forwarding May Fail

CGNAT means Carrier-Grade NAT.

![Mobile Carrier CGNAT](assets/diagrams/mobile-carrier-cgnat.png)

With CGNAT, your ISP may put your home router behind another NAT layer.

Flow:

```text
Home device -> Home router NAT -> ISP CGNAT -> Public internet
```

This means your router may not receive a real public IPv4 address.

Signs of CGNAT:

- Router WAN IP is in `100.64.0.0/10`
- Router WAN IP is private, such as `10.x.x.x` or `172.16.x.x`
- Port forwarding on the router does not work from the internet
- Public IP shown by websites is different from the router WAN IP

CGNAT makes direct inbound access difficult or impossible without ISP support.

Good solutions:

- Tailscale
- Tailscale subnet router
- Cloud VPS reverse tunnel
- IPv6, if your ISP provides usable IPv6 and you secure firewall rules
- Ask ISP for public IP or static IP, if available

## 12. Router VPN Server vs Router VPN Client

This is a very common beginner confusion.

### Type A: VPN Server on Router

Purpose:

```text
Access home devices remotely from outside.
```

This is what you want for home lab remote access.

Flow:

```text
Remote laptop -> VPN server on home router -> home LAN devices
```

### Type B: VPN Client on Router

Purpose:

```text
Send home internet traffic through a VPN provider.
```

This is used for privacy/location routing for devices at home.

It does not automatically let you access home devices from outside.

Memory line:

```text
Router VPN server = come into home network.
Router VPN client = send home traffic out through another VPN.
```

For beginners:

1. Learn SSH on same Wi-Fi.
2. Learn VPN server or Tailscale for remote access.
3. Avoid exposing SSH directly to the internet.

## 13. How Packets Flow Through a Home VPN

Suppose you are outside your home and want to SSH into the Raspberry Pi:

```bash
ssh pi@192.168.1.40
```

Before VPN, this private IP is not reachable from outside.

After VPN, the flow becomes:

```text
Laptop SSH packet to 192.168.1.40
  -> VPN client encrypts it
  -> Normal internet carries encrypted packet
  -> Home router/VPN server decrypts it
  -> Packet enters home LAN
  -> Raspberry Pi receives SSH on port 22
```

There are two layers:

![SSH vs VPN Layers](assets/diagrams/ssh-vs-vpn-layers.png)

| Layer | What it uses | Purpose |
|---|---|---|
| Outer layer | Public internet, ISP routing, NAT | Carries encrypted VPN packets |
| Inner layer | Private home IPs like `192.168.1.x` | Actual home lab communication |

## 14. Choosing the Right Method

| Situation | Recommended Method |
|---|---|
| Laptop and device are on same Wi-Fi | SSH to private LAN IP |
| You want access to many home devices from outside | Home router VPN server |
| ISP uses CGNAT and port forwarding fails | Tailscale or another overlay VPN |
| Only one remote device needs access | Tailscale on that device |
| Devices cannot run Tailscale | Tailscale subnet router |
| You want full GUI Windows access | VPN first, then RDP |
| You want terminal access to Linux | VPN first, then SSH |
| You are a beginner | Do not expose SSH directly to internet |

Simple rule:

```text
Same Wi-Fi = use local private IP.
Different network = connect VPN first, then use private IP.
CGNAT/no port forwarding = use Tailscale or subnet router.
```

## 15. Commands Cheat Sheet

### Linux Home Device

Install OpenSSH server:

```bash
sudo apt update
sudo apt install openssh-server
sudo systemctl enable --now ssh
sudo systemctl status ssh
```

Find IP:

```bash
ip addr
hostname -I
```

SSH from laptop:

```bash
ssh HOME_USER@HOME_SERVER_IP
```

### Raspberry Pi

```bash
sudo raspi-config
sudo systemctl enable --now ssh
hostname -I
ssh pi@RASPBERRY_PI_IP
```

### Windows OpenSSH Server

PowerShell as Administrator:

```powershell
Get-WindowsCapability -Online | Where-Object Name -like 'OpenSSH*'
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
Start-Service sshd
Set-Service -Name sshd -StartupType Automatic
```

SSH from another machine:

```bash
ssh WINDOWS_USER@WINDOWS_PC_IP
```

### Android Termux Optional Device

```bash
pkg update && pkg upgrade
pkg install openssh
passwd
sshd
whoami
ip addr show wlan0
termux-setup-storage
```

Connect:

```bash
ssh -p 8022 TERMUX_USERNAME@ANDROID_TERMUX_IP
```

Stop SSH:

```bash
pkill sshd
```

### SCP File Transfer

Copy file to home server:

```bash
scp file.txt HOME_USER@192.168.1.30:/home/HOME_USER/
```

Copy folder from home server:

```bash
scp -r HOME_USER@192.168.1.30:/home/HOME_USER/lab-notes .
```

Termux SCP uses uppercase `-P`:

```bash
scp -P 8022 -r TERMUX_USERNAME@ANDROID_TERMUX_IP:~/storage/pictures/bikes .
```

### Tailscale Subnet Router

On always-on Linux device inside home LAN:

```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up --advertise-routes=192.168.1.0/24
tailscale status
```

Then approve the advertised route in the Tailscale admin console.

### GitHub Push

```bash
git init
git add .
git commit -m "Add home lab SSH and VPN remote access writeup"
git branch -M main
git remote add origin https://github.com/GITHUB_USERNAME/home-lab-secure-remote-access.git
git push -u origin main
```

## 16. Troubleshooting

### Problem: SSH Connection Refused

Meaning:

```text
The device is reachable, but SSH server is not accepting connections.
```

Possible causes:

- SSH server is not installed.
- SSH service is stopped.
- Wrong port.
- Firewall blocks the port.

Fix:

```bash
sudo systemctl status ssh
sudo systemctl enable --now ssh
```

For Termux:

```bash
sshd
```

### Problem: SSH Connection Timed Out

Meaning:

```text
The laptop cannot reach the target IP/port.
```

Possible causes:

- Wrong IP address.
- Device is offline.
- Laptop is not on same Wi-Fi.
- VPN is not connected.
- Firewall blocks access.
- ISP CGNAT prevents inbound connection.

Fix:

```bash
ping TARGET_IP
tailscale ping TARGET_IP
ssh -v USER@TARGET_IP
```

### Problem: VPN Connects but LAN Devices Do Not Open

Possible causes:

- VPN server is not routing `192.168.1.0/24`.
- Client `AllowedIPs` or routes are wrong.
- Home firewall blocks VPN subnet.
- Device firewall allows only local subnet, not VPN subnet.
- Tailscale subnet route not approved.

Fix:

```bash
ip route
tracert 192.168.1.30
tailscale status
```

### Problem: SCP Usage Error

Correct structure:

```bash
scp [options] source destination
```

Wrong:

```bash
scp -r USER@192.168.1.30:/home/user/lab-notes
```

Correct:

```bash
scp -r USER@192.168.1.30:/home/user/lab-notes .
```

Important:

```text
Dot means the current directory on the machine where you run the command.
```

## 17. Security Best Practices

Use this lab only on owned or authorized devices.

Recommended:

- Use VPN before SSH for remote access.
- Do not expose SSH directly to the public internet.
- Use SSH keys instead of passwords when possible.
- Disable password SSH login after keys are working.
- Keep systems updated.
- Use strong router admin password.
- Enable 2FA on Tailscale or VPN identity provider.
- Remove old VPN profiles and old SSH keys.
- Do not invite unknown devices into your tailnet.
- Restrict firewall rules.
- Review SSH logs.
- Stop services you do not use.

Never upload these to GitHub:

- Real public IP
- Real DDNS hostname
- Private keys
- VPN config files with private keys
- Passwords
- Exact Tailscale IPs
- Sensitive screenshots
- Device serial numbers
- Personal email addresses

## 18. Screenshot Placeholders

Suggested screenshots for your GitHub report:

![Router VPN Placeholder](screenshots/01-router-vpn-placeholder.png)

![Home Devices Placeholder](screenshots/02-home-devices-placeholder.png)

![SSH Success Placeholder](screenshots/03-ssh-success-placeholder.png)

![VPN Connected Placeholder](screenshots/04-vpn-connected-placeholder.png)

| Screenshot | File |
|---|---|
| Router VPN page with sensitive data blurred | `screenshots/01-router-vpn-placeholder.png` |
| Home devices list with IPs anonymized | `screenshots/02-home-devices-placeholder.png` |
| Successful SSH session | `screenshots/03-ssh-success-placeholder.png` |
| VPN connected status | `screenshots/04-vpn-connected-placeholder.png` |

Use placeholders or blur sensitive details before publishing.

## 19. GitHub Repository Structure

```text
home-lab-secure-remote-access/
|-- README.md
|-- report.md
|-- commands.md
|-- troubleshooting.md
|-- networking-notes.md
|-- security-best-practices.md
|-- screenshots/
|   |-- 01-router-vpn-placeholder.png
|   |-- 02-home-devices-placeholder.png
|   |-- 03-ssh-success-placeholder.png
|   `-- 04-vpn-connected-placeholder.png
|-- assets/
|   `-- diagrams/
|       |-- same-wifi-ssh.png
|       |-- home-router-vpn.png
|       |-- nat-home-network.png
|       |-- mobile-carrier-cgnat.png
|       |-- tailscale-subnet-router.png
|       `-- ssh-vs-vpn-layers.png
|-- pdf/
|   `-- home-lab-secure-remote-access-report.pdf
`-- scripts/
    `-- generate_assets_and_pdf.py
```

## 20. Conclusion

This project demonstrates secure remote access for a beginner home lab.

It covers:

- SSH access to individual home devices
- SCP file transfer
- Private IP and public IP basics
- NAT and CGNAT
- Router VPN server vs router VPN client
- VPN access into a home network
- Tailscale direct device access
- Tailscale subnet router for devices that cannot run Tailscale
- Safer remote access without exposing SSH directly to the public internet

Final memory lines:

```text
SSH = secure login to one device.
VPN = secure tunnel into a network.
Router VPN server = enter your home network from outside.
Router VPN client = send home traffic out through a VPN provider.
Tailscale subnet router = reach LAN devices through one always-on Tailscale device.
```

## 21. References

- [OpenSSH project](https://www.openssh.com/)
- [Microsoft Learn: Get started with OpenSSH for Windows](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_install_firstuse)
- [WireGuard official quick start](https://www.wireguard.com/quickstart/)
- [Tailscale control and data planes](https://tailscale.com/docs/concepts/control-data-planes)
- [Tailscale DERP relay servers](https://tailscale.com/docs/reference/derp-servers)
- [Tailscale subnet routers](https://tailscale.com/docs/features/subnet-routers)
- [RFC 1918: Private IPv4 address space](https://datatracker.ietf.org/doc/html/rfc1918)
- [RFC 6598: Shared address space for CGNAT](https://datatracker.ietf.org/doc/html/rfc6598)

## Disclaimer

This project is for educational and personal device administration only. Remote access must only be performed on owned devices or systems where permission is granted. Unauthorized access is illegal and unethical.
