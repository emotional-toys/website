# Emotional Toys

**Stories and research companions for emotional exploration.**

[Emotional Toys](https://emotional.toys/) is a listening room and an ongoing study of the small signals that make a companion feel present: a pause, a voice, a gesture, a familiar shape. We make self-produced audio stories alongside animal-inspired research prototypes—not as replacements for human care, but as invitations to reflect on ourselves, one another, and the emotional lives we build around technology.

## Listen

The site currently features two stories in its listening room:

- **[The Star Mouse](https://emotional.toys/#stories)** — Fredric Brown’s cosmic tale, presented as a 48-minute audio story.
- **[Henry the Bear](https://emotional.toys/#stories)** — a short Emotional Toys narration about Henry, voiced with Kokoro.

Each story has its own artwork and browser-native playback controls, so listeners can settle in without leaving the page.

## Meet the companions

Emotional Toys is also home to a constellation of exploratory companion studies:

- **[Dot Pavie](https://dot-pavie.com/)** — a compact bench study of touch, motion, and explainable response
- **[Rhoda the Fox](https://rhoda-fox.com/)** — a fox-like companion concept for quiet presence and local interaction
- **[Henry the Bear](https://henry-bear.com/)** — a bear companion concept for familiar form and thoughtful agency
- **[Letty Fawn](https://letty-fawn.com/)** — a mobile study of routines, prompts, and long-life resilience

These advanced machine-intelligence toy concepts are guided by local, device-centred interaction; privacy; repairability; emotional clarity; consent; and humane boundaries. SMTWAA stands for **Shared Meaning Through Warm Artificial Animals**. Explore the [site](https://emotional.toys/) to meet them and read about the SMTWAA and KSEM research context.

### Domain protection

Canonical names and redirect-only aliases are recorded in [domains.md](domains.md). The redirect rules are enforced at Cloudflare, not by this static site repository.

## For collaborators

This repository contains the static site for [emotional.toys](https://emotional.toys/). The technical narration handoff below is retained for maintainers and internal agents.

### Tech stack

- **Site** uses HTML, CSS, and JavaScript with browser-native audio playback.
- **Hosting** runs Nginx and Cloudflare Tunnel on an ARM64 Raspberry Pi. Systemd handles startup, logs, and deployment polling. GitHub Actions checks public uptime, and Tailscale SSH provides administration access.
- **Animal-token prototype** uses rootless Podman, Foundry Anvil, Solidity, and OpenZeppelin ERC-721 on a private development chain. See the [prototype setup and tech stack](blockchain/README.md).

### Deployment on the site host

Push site changes to GitHub's `main` branch. The host's `supertoys-update.timer` checks for changes every 15 minutes. The updater publishes each release atomically and keeps the previous release on disk. Nginx serves the active release from `/var/lib/supertoys/current` on port 8080 over loopback. Cloudflare Tunnel serves the public hostname.

- Check the next poll with `systemctl list-timers supertoys-update.timer`.
- Deploy immediately on the host with `sudo systemctl start supertoys-update.service`.
- Read deployment and tunnel logs with `sudo journalctl -u supertoys-update.service -u cloudflared.service`. Nginx request and error logs are in `/var/log/nginx/`.

Deployment scripts and systemd units live in `deploy/`. The host runs its installed copy of the updater. Site pushes publish the root web files, media from `assets/` and `stories/`, and public files from `pages/`. The updater also maps the SMTWAA deck to its existing public URL.

The host refreshes APT package lists daily at 03:00 local time and installs available Debian security upgrades at 04:00. Automatic reboots are disabled. Upgrade logs are in `/var/log/unattended-upgrades/`.

The **Site uptime** workflow in GitHub Actions checks the public homepage and both audio tracks every 15 minutes from outside the host. Once the workflow is on the default branch, run it manually from the Actions tab to verify it. The account that enables the schedule can configure GitHub Actions notifications for failed runs. GitHub may pause scheduled workflows on public repositories after 60 days without repository activity.

### Backup and recovery

Keep an encrypted backup off the Pi and refresh it after host configuration changes. Preserve file ownership, permissions, and symlinks. GitHub holds the site source and updater, so the published files under `/var/lib/supertoys/` can be rebuilt from `main`.

- Save the Nginx site configuration and enabled-site symlink, plus any custom Nginx systemd overrides.
- Save `/etc/cloudflared/config.yml`, the `cloudflared.service` unit, and its systemd overrides. Keep the tunnel token in a password manager or retrieve the connector installation instructions from Cloudflare during recovery.
- Save `/etc/nftables.conf`, the deployment units, and the local APT and journald overrides. Keep access to the Tailscale admin account so you can enroll a replacement host.

After restoring, use the local console to validate Nginx with `sudo nginx -t` and the firewall with `sudo nft -c -f /etc/nftables.conf` before enabling services. Reboot while you have console access, then verify the public homepage and audio seeking, Tailscale SSH from a second device, and a successful run of the deployment timer. Keep tunnel tokens and Tailscale device credentials out of Git.

---

## Internal narration handoff

The site includes a cadence-focused story synthesizer that builds against the local [AeonVoice source](https://github.com/cartheur-voice/aeon-voice), rather than a published NuGet package. In the standard workspace layout, that checkout is `../../voice/aeon-voice`. AeonVoice owns engine synthesis and WAV encoding; this project owns story segmentation and deliberate pauses.

- Story input (default): `docs/myth-henry-the-supertoy`
- Narration output (default): `stories/henry/henry-aeonvoice.wav`
- Website playback integration: `index.html` (the Stories section uses the Kokoro Heart version; native controls, no automatic playback)
- Cadence project: `synthesizer/cadencer`
- Regeneration script: `scripts/synthesize-story-audio.sh`

### Regenerate narration

Default regeneration:

```bash
make story-audio-default
```

Custom story/output:

```bash
make story-audio STORY=docs/<story-file> OUTPUT=assets/<story-audio>.wav
```

Cadence modes:

- `CADENCE=adaptive` (default): sentence-by-sentence synthesis plus punctuation and length pauses.
- `CADENCE=raw`: single-pass synthesis without cadence shaping.

Example:

```bash
make story-audio STORY=docs/my-new-story OUTPUT=assets/my-new-story.wav CADENCE=adaptive
```

Voice profile override:

```bash
VOICE_PROFILE=Leena make story-audio-default
```

### Published story assets

- `stories/star-mouse/star-mouse-aeonvoice.mp3` — *The Star Mouse*
- `stories/star-mouse/star-mouse.jpg` — story cover artwork
- `stories/henry/henry-window-seat-v2.png` — story cover artwork source
- `stories/henry/henry-window-seat-v2.avif` — optimized story cover artwork
- `stories/henry/henry-window-seat-v2.webp` — fallback story cover artwork
- `stories/henry/henry-aeonvoice.wav` — synthesized narration source
- `stories/henry/henry-aeonvoice-prelude.wav` — web playback version, with the voiced title followed by an atmosphere prelude
- `stories/henry/henry-kokoro.wav` — alternate Kokoro narration, voice only
- `stories/henry/henry-kokoro-prelude.wav` — Kokoro narration with the same atmosphere prelude as the AeonVoice version
- `stories/henry/henry-kokoro-heart-090-prelude.wav` — slower Heart voice narration with the same prelude

### Maintenance notes

- Build the local AeonVoice Linux runtime before synthesizing; the story tool copies its current native libraries and the Leena/English resources into its output at build time.
- If AeonVoice lives elsewhere, pass its checkout path with `dotnet run --project synthesizer/cadencer -p:AeonVoiceSourceRoot=/absolute/path/to/aeon-voice -- ...`.
- Cadence is implemented in `synthesizer/cadencer/Program.cs`; evolve its pause and segmentation rules there.
- `PrepareForNarration` keeps the branded spelling `Supertoy` in source text while passing the unambiguous spoken form “Super toy” to the voice engine.
- If narration fails to load, first verify that the referenced audio file exists, then reload the page.

#### Rootless podman

Yes. Rootless Podman on your ARM64 Pi is a good fit for a private blockchain prototype. Foundry publishes a native ARM64 image, and its Anvil tool runs a local Ethereum development chain without syncing a public blockchain. Setup should be straightforward. Foundry ARM64 releases · Anvil documentation

For the Emotional Toys idea, I’d start with one animal token and test the experience of claiming it and seeing it in a wallet. Run Anvil on demand, give the container CPU and memory limits, and bind its RPC to loopback. You can reach it from your laptop through your existing Tailscale SSH connection without adding a public route. Podman resource limits

I’d skip running an Ethereum mainnet node on this host. The Pi has about 8 GB of RAM and 102 GB free, and a full node calls for substantially more memory and SSD capacity. Anvil lets you find out whether the token adds something to the product before taking on that infrastructure. Ethereum node hardware guidance
