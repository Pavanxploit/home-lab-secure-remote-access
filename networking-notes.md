# Networking Notes

## IP Address

An IP address identifies a device or interface on a network.

Example:

```text
Router: 192.168.1.1
Home server: 192.168.1.30
Raspberry Pi: 192.168.1.40
VPN client: 10.8.0.2
```

## Port

A port identifies a service running on a device.

```text
IP address = which device
Port number = which service
```

Examples:

| Service | Port |
|---|---:|
| SSH | `22` |
| Termux SSH | `8022` |
| HTTP | `80` |
| HTTPS | `443` |
| RDP | `3389` |
| WireGuard | usually `51820/UDP` |
| OpenVPN | often `1194/UDP` |

## Private IP Address

Private IPs are used inside local networks.

Common private ranges:

```text
10.0.0.0/8
172.16.0.0/12
192.168.0.0/16
```

Private IPs can repeat in different homes.

Example:

```text
Your server: 192.168.1.30
Friend's laptop: 192.168.1.30
```

Both are valid because they are inside different private networks.

## Public IP Address

A public IP is visible on the internet.

One public IP can represent:

- One home router
- Many devices behind NAT
- A VPN server
- Many users behind CGNAT
- Many websites behind load balancing

Memory line:

```text
Private IP = local identity.
Public IP = internet-facing identity.
```

## NAT

NAT means Network Address Translation.

Home example:

```text
Home server: 192.168.1.30
Router LAN IP: 192.168.1.1
Router public IP: PUBLIC_IP
```

Outgoing flow:

```text
192.168.1.30:50544 -> youtube.com:443
PUBLIC_IP:62001 -> youtube.com:443
```

The router remembers the mapping:

```text
PUBLIC_IP:62001 = 192.168.1.30:50544
```

When the reply comes back, the router sends it to the correct internal device.

## CGNAT

CGNAT means Carrier-Grade NAT.

It is NAT done by the ISP before traffic reaches the public internet.

Flow:

```text
Home device -> Home router NAT -> ISP CGNAT -> Internet
```

CGNAT often prevents normal port forwarding.

The shared address range `100.64.0.0/10` is commonly used for CGNAT infrastructure.

## SSH

SSH provides secure terminal access to one machine.

Example:

```bash
ssh HOME_USER@192.168.1.30
```

SSH requires:

- Network reachability
- SSH server running on target
- Correct username
- Password or SSH key
- Firewall allowing the SSH port

## SCP

SCP copies files over SSH.

Structure:

```bash
scp [options] source destination
```

Example:

```bash
scp file.txt HOME_USER@192.168.1.30:/home/HOME_USER/
scp -r HOME_USER@192.168.1.30:/home/HOME_USER/lab-notes .
```

## VPN

A VPN creates an encrypted network tunnel.

After connecting to a home VPN, your laptop can reach private home IPs:

```text
192.168.1.20
192.168.1.30
192.168.1.40
```

VPN does not replace SSH. It only gives network access.

After VPN:

```bash
ssh HOME_USER@192.168.1.30
```

## Router VPN Server

Purpose:

```text
Remote laptop enters home network.
```

Flow:

```text
Remote laptop -> Internet -> home router VPN server -> home LAN
```

## Router VPN Client

Purpose:

```text
Home devices send traffic out through a VPN provider.
```

This is not the same as remote access into your home network.

## Tailscale

Tailscale creates a private mesh network on top of the normal internet.

It is useful when:

- Port forwarding is not possible
- ISP uses CGNAT
- You want simple device-to-device access
- You want a subnet router for home LAN access

Tailscale IPs often look like:

```text
100.x.x.x
```

Do not confuse a Tailscale `100.x.x.x` IP with a CGNAT `100.64.0.0/10` address. Identify the address by where it appears and how it is used.

