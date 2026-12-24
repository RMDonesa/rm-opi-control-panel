# NAS clip web server (`cctv-clips`)

Serves saved clips read-only to NPM, which adds the panel login (`/cctv/clips/` in
`docs/npm/opi-host8-advanced.conf`). Listens on `127.0.0.1:8092` only; NPM uses host
networking, so it reaches it and the LAN does not. Config: `nas/cctv_clips_web.conf`.

Install (on the NAS, once):

```bash
mkdir -p /mnt/main_data/Backup/cctv_clips /mnt/main_data/Backup/printer_videos /mnt/cache_drive/appdata/cctv_clips
cp cctv_clips_web.conf /mnt/cache_drive/appdata/cctv_clips/
docker run -d --name cctv-clips --restart unless-stopped --memory 64m \
  -p 127.0.0.1:8092:80 \
  -v /mnt/cache_drive/appdata/cctv_clips/cctv_clips_web.conf:/etc/nginx/conf.d/default.conf:ro \
  -v /mnt/cache_drive/cctv_clips:/clips/ssd:ro \
  -v /mnt/main_data/Backup/cctv_clips:/clips/hdd:ro \
  -v /mnt/main_data/Backup/printer_videos:/clips/printers:ro \
  nginx:alpine
```

Check: `curl -s 127.0.0.1:8092/ssd/` lists days as JSON. After editing the conf:
`docker exec cctv-clips nginx -s reload`.

3D printer timelapses (`printer_videos.py` on the Pi, `nas/printer_video.sh` here) are served
from `/printers/<printer>/` by the same container. A container made before that mount existed
must be recreated once: `docker rm -f cctv-clips`, then the `docker run` above. Copy
`printer_video.sh` next to the conf and `chmod +x` it.

Record button (`cctv_record.py` on the Pi): copy `cctv_record.sh` to
`/mnt/cache_drive/appdata/cctv_clips/` and `chmod +x` it. Check: `cctv_record.sh status`
prints nothing when no camera records.
