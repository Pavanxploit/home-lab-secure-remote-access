# Security Best Practices

## Main Rule

```text
Do not expose SSH directly to the public internet as a beginner.
Use VPN first, then SSH to internal home devices.
```

## Access Only Authorized Devices

Use this project only for:

- Your own home lab
- Your own laptop/server/router
- College lab systems where permission is granted
- Client systems where you have written authorization

Unauthorized access is illegal and unethical.

## Protect SSH

Recommended:

- Use SSH keys instead of passwords.
- Use strong passphrases for private keys.
- Disable password login after keys are tested.
- Keep OpenSSH updated.
- Restrict SSH using firewall rules.
- Do not reuse passwords.
- Review logs.

Linux SSH logs:

```bash
sudo journalctl -u ssh
sudo tail -f /var/log/auth.log
```

Generate SSH key:

```bash
ssh-keygen -t ed25519 -C "home-lab-key"
```

Copy key:

```bash
ssh-copy-id HOME_USER@HOME_SERVER_IP
```

## Protect VPN

Recommended:

- Use WireGuard, OpenVPN, IPsec, or Tailscale from trusted sources.
- Use unique VPN profiles for each user/device.
- Remove lost or old devices.
- Keep router firmware updated.
- Enable 2FA where the VPN identity provider supports it.
- Do not share VPN config files publicly.
- Do not commit private keys.

## Router Safety

Recommended:

- Change default router admin password.
- Disable remote router admin access from the public internet unless required.
- Keep firmware updated.
- Use a separate guest Wi-Fi for guests and IoT devices.
- Do not expose random internal ports.
- Document port forwards and remove old ones.

## Tailscale Safety

Recommended:

- Use your own Tailscale account.
- Enable 2FA on the login provider.
- Do not invite unknown users or devices.
- Review the machines list regularly.
- Remove devices you no longer use.
- Use ACLs when your tailnet grows.
- Be careful with exit nodes and subnet routers.

## GitHub Safety

Never upload:

- Passwords
- Private keys
- VPN config files containing private keys
- Real public IP addresses
- Real DDNS hostname
- Exact Tailscale IPs
- Personal email addresses
- Device serial numbers
- Sensitive screenshots
- Router admin screenshots without blurring

Use placeholders:

```text
HOME_PUBLIC_IP
HOME_DDNS_NAME
HOME_SERVER_IP
VPN_CLIENT_IP
TAILSCALE_IP
GITHUB_USERNAME
```

## Screenshot Safety

Before posting screenshots:

- Blur public IPs.
- Blur email addresses.
- Blur device names if personal.
- Blur QR codes.
- Blur private keys.
- Blur VPN config secrets.
- Blur Tailscale machine names if sensitive.

## Service Hygiene

Stop services you do not need.

For Termux:

```bash
pkill sshd
termux-wake-unlock
```

For Linux:

```bash
sudo systemctl stop ssh
```

Only stop SSH if you have another way to access the device locally.

## Beginner Safe Design

Recommended home lab design:

```text
Remote laptop
  -> VPN
  -> home LAN
  -> SSH/RDP/web dashboard to internal devices
```

Avoid:

```text
Internet
  -> public SSH port
  -> internal device
```

The VPN-first design reduces exposure and makes the lab easier to secure.

