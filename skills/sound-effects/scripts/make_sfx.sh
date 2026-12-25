#!/bin/bash
# Synthesize a small royalty-free SFX library with ffmpeg only (no downloads).
# Usage: make_sfx.sh [OUT_DIR]   (default: ~/.claude/skills/sound-effects/library)
set -e
OUT="${1:-$HOME/.claude/skills/sound-effects/library}"
mkdir -p "$OUT"
SR=48000
gen() { # name, duration, expression-or-filtergraph
  ffmpeg -v error -y -f lavfi -i "$3" -t "$2" -ar $SR -ac 2 -c:a pcm_s16le "$OUT/$1.wav"
}
noise() { # name, duration, color, filters
  ffmpeg -v error -y -f lavfi -i "anoisesrc=c=$3:r=$SR:a=0.8:d=$2" -af "$4" -ac 2 -c:a pcm_s16le "$OUT/$1.wav"
}

# pop: short pitch-dropping blip (text/caption pop-in)
gen pop 0.12 "aevalsrc='0.9*sin(2*PI*(900*t-2500*t*t))*exp(-38*t)':s=$SR"
# click: tiny UI tick
gen click 0.05 "aevalsrc='0.8*sin(2*PI*2200*t)*exp(-120*t)':s=$SR"
# ding: bright bell (positive point, number reveal)
gen ding 1.2 "aevalsrc='0.45*(sin(2*PI*1568*t)+0.5*sin(2*PI*3136*t)+0.25*sin(2*PI*4704*t))*exp(-4*t)':s=$SR"
# cash: two quick coin hits + ring (money / buy / profit)
gen cash 0.9 "aevalsrc='0.5*(sin(2*PI*2637*t)+0.6*sin(2*PI*3951*t))*exp(-9*t)+0.5*gt(t,0.09)*(sin(2*PI*3520*(t-0.09))+0.6*sin(2*PI*5274*(t-0.09)))*exp(-6*(t-0.09))':s=$SR"
# boom: deep sub hit (big reveal, title, score)
gen boom 1.0 "aevalsrc='0.95*sin(2*PI*(70*t-30*t*t))*exp(-5*t)':s=$SR"
# fail: descending sad trombone-ish buzz (loss, bad news)
gen fail 1.1 "aevalsrc='0.35*(sin(2*PI*(330-140*t)*t)+0.5*sin(4*PI*(330-140*t)*t))*(1-exp(-30*t))*exp(-1.8*t)':s=$SR"
# tick: clock tick (counting, list items)
gen tick 0.04 "aevalsrc='0.7*sin(2*PI*3200*t)*exp(-180*t)':s=$SR"
# whoosh: band-passed noise swell (card/image slide-in, transitions)
noise whoosh 0.45 pink "bandpass=f=1400:width_type=h:w=1800,afade=t=in:d=0.2:curve=qsin,afade=t=out:st=0.2:d=0.25:curve=qsin,volume=1.6"
# swish: faster, brighter whoosh (quick cut / zoom punch)
noise swish 0.22 white "highpass=f=2500,lowpass=f=9000,afade=t=in:d=0.08,afade=t=out:st=0.08:d=0.14,volume=1.4"
# riser: rising tone + noise build (before a reveal)
ffmpeg -v error -y -f lavfi -i "aevalsrc='0.3*sin(2*PI*(200*t+300*t*t))*(t/1.5)':s=$SR:d=1.5" \
  -f lavfi -i "anoisesrc=c=white:r=$SR:a=0.25:d=1.5" \
  -filter_complex "[1]highpass=f=3000,afade=t=in:d=1.5:curve=exp[n];[0][n]amix=inputs=2:normalize=0,afade=t=out:st=1.4:d=0.1" \
  -ac 2 -c:a pcm_s16le "$OUT/riser.wav"

ls "$OUT"
