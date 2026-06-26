# Secure Remote Access to Home Lab Devices Using SSH and VPN

**Author:** pavan-kumar

This project is a beginner-friendly cybersecurity and networking writeup about accessing home devices securely from anywhere.

The main idea is simple:

```text
SSH = securely log in to one device
VPN = securely enter your home network, then access many devices
```

Instead of exposing SSH ports directly to the public internet, this lab explains safer ways to reach home devices through a home router VPN server, WireGuard/OpenVPN, or Tailscale subnet routing.

## What You Will Learn

- How SSH works for remote terminal access.
- Why every home device needs its own SSH server if you want SSH access to it.
- Why a VPN is different from SSH.
- How a router VPN server lets you access your home LAN from outside.
- How Tailscale can help when port forwarding is blocked by CGNAT.
- What private IP, public IP, NAT, CGNAT, and ports mean.
- How to safely design a beginner home lab.
- Why you should not expose SSH directly to the internet.

## Access Methods

| Method | Best For | Example |
|---|---|---|
| Same Wi-Fi SSH | Local practice at home | `ssh user@192.168.1.30` |
| VPN to home network | Remote access to many home devices | Connect VPN, then `ssh user@192.168.1.30` |
| Tailscale on each device | Easy device-to-device access | `ssh user@100.x.x.x` |
| Tailscale subnet router | Access LAN devices that cannot run Tailscale | Connect Tailscale, then access `192.168.1.x` |

## Repository Structure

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

## Diagrams

### Deep Visual: SSH Connection

![SSH Connection Deep Visual](assets/visuals/ssh-connection-deep-visual.png)

### Deep Visual: VPN Remote Access

![VPN Remote Access Deep Visual](assets/visuals/vpn-remote-access-deep-visual.png)

### Same Wi-Fi SSH

![Same Wi-Fi SSH](assets/diagrams/same-wifi-ssh.png)

### Home Router VPN

![Home Router VPN](assets/diagrams/home-router-vpn.png)

### NAT Home Network

![NAT Home Network](assets/diagrams/nat-home-network.png)

### Tailscale Subnet Router

![Tailscale Subnet Router](assets/diagrams/tailscale-subnet-router.png)

## Main Commands

SSH into a Linux home server on the same Wi-Fi:

```bash
ssh HOME_USER@HOME_SERVER_IP
```

SSH into a Raspberry Pi:

```bash
ssh pi@RASPBERRY_PI_IP
```

SSH into an Android Termux device if you also use Termux:

```bash
ssh -p 8022 TERMUX_USERNAME@ANDROID_TERMUX_IP
```

Connect to your VPN first, then SSH to home devices using their LAN IPs:

```bash
ssh HOME_USER@192.168.1.30
ssh NAS_USER@192.168.1.20
ssh PI_USER@192.168.1.40
```

Copy files using SCP:

```bash
scp file.txt HOME_USER@192.168.1.30:/home/HOME_USER/
scp -r HOME_USER@192.168.1.30:/home/HOME_USER/lab-notes .
```

## Important Safety Rule

Do not expose SSH directly to the public internet unless you fully understand firewall rules, key-based authentication, fail2ban or rate limiting, updates, logs, and the risk of brute-force attacks.

Beginner-safe approach:

```text
Remote laptop -> VPN -> Home network -> SSH to internal device
```

## Placeholder Values

Use placeholders in public reports and screenshots:

| Placeholder | Meaning |
|---|---|
| `HOME_LAN_SUBNET` | Example: `192.168.1.0/24` |
| `ROUTER_LAN_IP` | Example: `192.168.1.1` |
| `HOME_SERVER_IP` | Example: `192.168.1.30` |
| `NAS_IP` | Example: `192.168.1.20` |
| `VPN_CLIENT_IP` | Example: `10.8.0.2` |
| `TAILSCALE_IP` | Example: `100.x.x.x` |
| `GITHUB_USERNAME` | Your GitHub username |

Never commit real passwords, private keys, public IPs, Tailscale IPs, exact device names, or sensitive screenshots.

## PDF Report

The polished PDF version is here:

[pdf/home-lab-secure-remote-access-report.pdf](pdf/home-lab-secure-remote-access-report.pdf)

## Disclaimer

This project is for education and personal device administration only. Remote access must only be performed on devices you own or systems where you have permission. Unauthorized access is illegal and unethical.
