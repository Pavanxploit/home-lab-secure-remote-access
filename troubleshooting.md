# Troubleshooting Guide

## Quick Rule

```text
Same Wi-Fi = use local IP.
Different network = connect VPN first, then use local IP.
CGNAT/no port forwarding = use Tailscale or a subnet router.
```

## Problem: SSH Connection Refused

Meaning:

```text
The target device is reachable, but no SSH service is accepting the connection.
```

Common causes:

- SSH server is not installed.
- SSH service is stopped.
- Wrong port.
- Device firewall blocks SSH.
- You are connecting to a device that does not support SSH.

Fix on Linux:

```bash
sudo systemctl status ssh
sudo systemctl enable --now ssh
```

Fix on Termux:

```bash
sshd
```

Check port:

```bash
ssh -v HOME_USER@HOME_SERVER_IP
ssh -v -p 8022 TERMUX_USERNAME@ANDROID_TERMUX_IP
```

## Problem: SSH Connection Timed Out

Meaning:

```text
The laptop cannot reach the target IP and port.
```

Common causes:

- Wrong IP address.
- Device is off.
- Laptop and device are not on same Wi-Fi.
- VPN is not connected.
- VPN route to home LAN is missing.
- Firewall blocks the traffic.
- ISP CGNAT prevents inbound port forwarding.

Checks:

```bash
ping TARGET_IP
ssh -v USER@TARGET_IP
ip route
```

Windows:

```powershell
ping TARGET_IP
tracert TARGET_IP
route print
```

## Problem: VPN Connects but Home Devices Do Not Open

Common causes:

- VPN server does not route `HOME_LAN_SUBNET`.
- VPN client does not have the correct allowed routes.
- Home device firewall blocks the VPN subnet.
- Tailscale subnet route is not approved.
- IP forwarding is not enabled on the subnet router.
- Home LAN subnet conflicts with remote network subnet.

Example conflict:

```text
Home network: 192.168.1.0/24
College Wi-Fi: 192.168.1.0/24
```

This can confuse routing. Prefer a less common home subnet like:

```text
192.168.50.0/24
10.10.10.0/24
```

## Problem: SCP Usage Error

SCP structure:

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
Dot means the current folder on the machine where you run the command.
```

## Problem: Files Copied to the Wrong Device

Cause:

```text
You ran the SCP command from a different machine than you thought.
```

Rule:

```text
If you run SCP on laptop, dot means laptop current folder.
If you run SCP inside SSH session, dot means remote device current folder.
```

## Problem: Public IP Does Not Reach Home Router

Common causes:

- ISP uses CGNAT.
- Router WAN IP is not a real public IP.
- Port forwarding is not configured.
- ISP blocks inbound ports.
- Dynamic public IP changed.

Better beginner solution:

```text
Use Tailscale or a router/VPS VPN design instead of exposing SSH.
```

## Problem: Tailscale Works for One Device but Not LAN Devices

Possible cause:

```text
Tailscale is installed on one device, but subnet routing is not configured.
```

Fix:

```bash
sudo tailscale up --advertise-routes=192.168.1.0/24
```

Then approve the subnet route in the Tailscale admin console.

## Problem: Android Termux SSH Stops Working

Common causes:

- Android killed Termux in background.
- `sshd` is not running.
- Phone changed Wi-Fi IP.
- Wrong port was used.

Fix:

```bash
sshd
termux-wake-lock
whoami
ip addr show wlan0
```

Connect:

```bash
ssh -p 8022 TERMUX_USERNAME@ANDROID_TERMUX_IP
```

## Final Troubleshooting Flow

1. Is the device powered on?
2. Is the IP correct?
3. Is the SSH server running?
4. Is the port correct?
5. Are you on same Wi-Fi?
6. If remote, is VPN connected?
7. Does the VPN route include the home LAN?
8. Is a firewall blocking access?
9. Is CGNAT blocking inbound connections?
10. Are you using the correct username?

