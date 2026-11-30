#!/usr/bin/env bash
# Usage: docs/meridian/calls/render.sh <call-key> [professor|rowan]
# Renders docs/meridian/calls/<call-key>.txt with ElevenLabs, adds line static, writes public/audio/calls/<call-key>.mp3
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

curl -sf -o "$work/raw.mp3" "https://api.elevenlabs.io/v1/text-to-speech/$voice?output_format=mp3_44100_128" \
    -H "xi-api-key: $api_key" -H "Content-Type: application/json" \
    -d "{\"text\": $text, \"model_id\": \"eleven_multilingual_v2\", \"voice_settings\": {\"stability\": 0.4, \"similarity_boost\": 0.8, \"style\": 0.35, \"use_speaker_boost\": true}}"

ffmpeg -loglevel error -y \
    -f lavfi -t 1.2 -i "anoisesrc=color=pink:amplitude=0.35:sample_rate=44100" \
    -i "$work/raw.mp3" \
    -f lavfi -t 0.7 -i "anoisesrc=color=white:amplitude=0.25:sample_rate=44100" \
    -filter_complex "\
[0:a]highpass=f=600,lowpass=f=5000,afade=t=in:d=0.1,afade=t=out:st=0.7:d=0.5,aformat=channel_layouts=mono[intro];\
[1:a]aformat=channel_layouts=mono,highpass=f=220,lowpass=f=4800,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,volume=1.1[v];\
anoisesrc=color=brown:amplitude=0.012:sample_rate=44100,highpass=f=300,aformat=channel_layouts=mono[bed];\
[v][bed]amix=inputs=2:duration=first:normalize=0[voice];\
[2:a]highpass=f=900,afade=t=in:d=0.02,afade=t=out:st=0.2:d=0.5,aformat=channel_layouts=mono[outro];\
[intro][voice][outro]concat=n=3:v=0:a=1,loudnorm=I=-16:TP=-1.5[out]" \
    -map "[out]" -ar 44100 -b:a 128k "public/audio/calls/$key.mp3"

rm -r "$work"
echo "public/audio/calls/$key.mp3"
