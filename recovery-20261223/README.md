# Pinball Connect recovery · 23 December 2026

This AES-256-GCM snapshot holds two full Git bundles, 17 Core RAW files, registry databases, training and replay JSON, legacy Fish Tales captures, local five-frame samples, pytest cache and the December validation reports and replay executable. The private key is stored separately on the originating Mac. Keep the decrypted archive private. The bench snapshot includes local network settings. No deployment is required.

In a fresh private directory with Python 3 and cryptography installed, set RECOVERY to the absolute path of this README's directory and KEY to the private key file path. Run the following commands.

```sh
umask 077
python3 "$RECOVERY/restore.py" "$KEY"
tar -xzf snapshot.tar.gz
git clone recognition.bundle core
git clone bench.bundle bench
git -C core fetch ../recognition.bundle refs/remotes/origin/feature/pinball-connect-baseline:refs/heads/recovered-baseline
```

Expected commits are 1705aee for Core, 2c70a7a for bench and 882e515 for baseline. The runtime directory is a historical copy. Keep it separate from live storage. Games 22–24 contain two-, three- and four-player examples. Tests and documentation are under core/apps/pinball-connect. Historical results do not represent a new test run.
