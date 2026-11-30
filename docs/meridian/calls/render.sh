#!/usr/bin/env bash
# Usage: docs/meridian/calls/render.sh <call-key> [professor|rowan]
# Renders docs/meridian/calls/<call-key>.txt with Eleven v4 (voice's own settings; [tags] are acted), adds light static, writes public/audio/calls/<call-key>.mp3
set -euo pipefail
cd "$(dirname "$0")/../../.."

key="$1"
case "${2:-professor}" in
    professor) voice="p5BryD9Rats3rwpHcx18" ;;
    rowan) voice="${ROWAN_VOICE_ID:?Set ROWAN_VOICE_ID}" ;;
    *) echo "Unknown caller $2" >&2; exit 1 ;;
esac

api_key=$(grep '^ELEVENLABS_API_KEY=' .env | cut -d= -f2- | tr -d '"')
work=$(mktemp -d)
text=$(python3 -c 'import json,sys; print(json.dumps(open(sys.argv[1]).read()))' "docs/meridian/calls/$key.txt")

curl -sf -o "$work/raw.mp3" "https://api.elevenlabs.io/v1/text-to-speech/$voice?output_format=mp3_44100_192" \
    -H "xi-api-key: $api_key" -H "Content-Type: application/json" \
    -d "{\"text\": $text, \"model_id\": \"eleven_v4\"}"

ffmpeg -loglevel error -y \
    -f lavfi -t 1.0 -i "anoisesrc=color=pink:amplitude=0.2:sample_rate=44100" \
    -i "$work/raw.mp3" \
    -f lavfi -t 0.5 -i "anoisesrc=color=white:amplitude=0.12:sample_rate=44100" \
    -filter_complex "\
[0:a]highpass=f=600,afade=t=in:d=0.1,afade=t=out:st=0.5:d=0.5,aformat=channel_layouts=mono:sample_rates=44100[intro];\
[1:a]aformat=channel_layouts=mono:sample_rates=44100[voice];\
[2:a]highpass=f=900,afade=t=out:st=0.1:d=0.4,aformat=channel_layouts=mono:sample_rates=44100[outro];\
[intro][voice][outro]concat=n=3:v=0:a=1[out]" \
    -map "[out]" -b:a 192k "public/audio/calls/$key.mp3"

rm -r "$work"
echo "public/audio/calls/$key.mp3"
