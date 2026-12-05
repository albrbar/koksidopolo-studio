#!/usr/bin/env bash
# Agent 2 (Sound Designer) - ep01 sound bed render. 2-pass EBU R128 loudnorm to -20 LUFS / TP <= -2 dBTP.
# جميع الحقوق محفوظة © مؤسسة قمت – د. رجب البربار
set -euo pipefail
OUT="/home/user/koksidopolo-studio/production/ep01/agent2_sound_bed.wav"
read -r -d '' FC <<'EOF' || true
[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:60.000,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:st=0:d=2.5,afade=t=out:st=57.000:d=3.0,adelay=0|0[a0];
[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:10.500,asetpts=PTS-STARTPTS,volume=0.9,afade=t=in:st=0:d=1.0,afade=t=out:st=9.000:d=1.5,adelay=5000|5000[a1];
[2:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:15.000,asetpts=PTS-STARTPTS,volume=0.25,afade=t=in:st=0:d=1.5,afade=t=out:st=13.000:d=2.0,adelay=5000|5000[a2];
[3:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:5.500,asetpts=PTS-STARTPTS,volume=0.8,afade=t=in:st=0:d=0.8,afade=t=out:st=4.500:d=1.0,adelay=15000|15000[a3];
[4:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:10.500,asetpts=PTS-STARTPTS,volume=0.3,afade=t=in:st=0:d=1.0,afade=t=out:st=9.000:d=1.5,adelay=15000|15000[a4];
[5:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:15.000,asetpts=PTS-STARTPTS,volume=0.9,afade=t=in:st=0:d=1.0,afade=t=out:st=13.500:d=1.5,adelay=20000|20000[a5];
[6:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:5.500,asetpts=PTS-STARTPTS,volume=0.25,afade=t=in:st=0:d=0.8,afade=t=out:st=4.500:d=1.0,adelay=25000|25000[a6];
[7:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:16.000,asetpts=PTS-STARTPTS,volume=0.45,afade=t=in:st=0:d=1.5,afade=t=out:st=14.500:d=1.5,adelay=29500|29500[a7];
[8:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:15.000,asetpts=PTS-STARTPTS,volume=0.4,afade=t=in:st=0:d=1.0,afade=t=out:st=13.500:d=1.5,adelay=30000|30000[a8];
[9:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:10.500,asetpts=PTS-STARTPTS,volume=0.7,afade=t=in:st=0:d=0.5,afade=t=out:st=8.500:d=2.0,adelay=45000|45000[a9];
[10:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:5.500,asetpts=PTS-STARTPTS,volume=0.35,afade=t=in:st=0:d=0.5,afade=t=out:st=4.500:d=1.0,adelay=45000|45000[a10];
[11:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:6.000,asetpts=PTS-STARTPTS,volume=0.2,afade=t=in:st=0:d=1.0,afade=t=out:st=4.000:d=2.0,adelay=50000|50000[a11];
[12:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:46.000,asetpts=PTS-STARTPTS,volume='0.22+0.33*t/46':eval=frame,afade=t=in:st=0:d=2.0,afade=t=out:st=45.000:d=1.0,adelay=4000|4000[a12];
[13:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:11.000,asetpts=PTS-STARTPTS,volume=0.3,afade=t=in:st=0:d=1.5,afade=t=out:st=9.500:d=1.5,adelay=9500|9500[a13];
[14:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:6.000,asetpts=PTS-STARTPTS,volume=0.35,afade=t=in:st=0:d=1.0,afade=t=out:st=5.000:d=1.0,adelay=29500|29500[a14];
[15:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:20.000,asetpts=PTS-STARTPTS,volume='0.35+0.45*t/20':eval=frame,afade=t=in:st=0:d=1.0,afade=t=out:st=19.600:d=0.4,adelay=30000|30000[a15];
[16:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:5.500,asetpts=PTS-STARTPTS,volume=0.35,afade=t=in:st=0:d=1.0,afade=t=out:st=4.000:d=1.5,adelay=25000|25000[a16];
[17:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:5.000,asetpts=PTS-STARTPTS,volume=0.65,afade=t=in:st=0:d=0.5,afade=t=out:st=4.400:d=0.6,adelay=45000|45000[a17];
[18:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:4.100,asetpts=PTS-STARTPTS,volume=0.5,afade=t=in:st=0:d=0.3,afade=t=out:st=2.900:d=1.2,adelay=50400|50400[a18];
[19:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:4.100,asetpts=PTS-STARTPTS,volume=0.4,afade=t=in:st=0:d=0.5,afade=t=out:st=2.100:d=2.0,adelay=55200|55200[a19];
[20:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:3.605,asetpts=PTS-STARTPTS,volume=0.9,afade=t=in:st=0:d=0.01,afade=t=out:st=3.555:d=0.05,adelay=400|400[a20];
[21:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:3.709,asetpts=PTS-STARTPTS,volume=0.45,afade=t=in:st=0:d=0.01,afade=t=out:st=3.659:d=0.05,adelay=3600|3600[a21];
[22:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:3.500,asetpts=PTS-STARTPTS,volume=0.45,afade=t=in:st=0:d=0.01,afade=t=out:st=3.200:d=0.3,adelay=6000|6000[a22];
[23:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:3.422,asetpts=PTS-STARTPTS,volume=0.8,afade=t=in:st=0:d=0.01,afade=t=out:st=3.372:d=0.05,adelay=7400|7400[a23];
[24:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:2.500,asetpts=PTS-STARTPTS,volume=0.4,afade=t=in:st=0:d=0.01,afade=t=out:st=2.200:d=0.3,adelay=8000|8000[a24];
[25:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:4.500,asetpts=PTS-STARTPTS,volume=0.35,afade=t=in:st=0:d=0.01,afade=t=out:st=4.200:d=0.3,adelay=10300|10300[a25];
[26:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:2.534,asetpts=PTS-STARTPTS,volume=0.8,afade=t=in:st=0:d=0.01,afade=t=out:st=2.484:d=0.05,adelay=12000|12000[a26];
[27:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:1.097,asetpts=PTS-STARTPTS,volume=0.45,afade=t=in:st=0:d=0.01,afade=t=out:st=1.047:d=0.05,adelay=13600|13600[a27];
[28:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:1.228,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:st=0:d=0.01,afade=t=out:st=1.178:d=0.05,adelay=15800|15800[a28];
[29:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:0.679,asetpts=PTS-STARTPTS,volume=0.9,afade=t=in:st=0:d=0.01,afade=t=out:st=0.629:d=0.05,adelay=18600|18600[a29];
[30:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:4.101,asetpts=PTS-STARTPTS,volume=0.9,afade=t=in:st=0:d=0.01,afade=t=out:st=4.051:d=0.05,adelay=20300|20300[a30];
[31:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:4.101,asetpts=PTS-STARTPTS,volume=0.9,afade=t=in:st=0:d=0.01,afade=t=out:st=4.051:d=0.05,adelay=22400|22400[a31];
[32:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:2.000,asetpts=PTS-STARTPTS,volume=0.25,afade=t=in:st=0:d=0.01,afade=t=out:st=1.700:d=0.3,adelay=23000|23000[a32];
[33:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:2.534,asetpts=PTS-STARTPTS,volume=0.7,afade=t=in:st=0:d=0.01,afade=t=out:st=2.484:d=0.05,adelay=25600|25600[a33];
[34:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:1.228,asetpts=PTS-STARTPTS,volume=0.4,afade=t=in:st=0:d=0.01,afade=t=out:st=1.178:d=0.05,adelay=27200|27200[a34];
[35:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:3.709,asetpts=PTS-STARTPTS,volume=0.5,afade=t=in:st=0:d=0.01,afade=t=out:st=3.659:d=0.05,adelay=31000|31000[a35];
[36:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:2.534,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.01,afade=t=out:st=2.484:d=0.05,adelay=32600|32600[a36];
[37:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:3.709,asetpts=PTS-STARTPTS,volume=0.75,afade=t=in:st=0:d=0.01,afade=t=out:st=3.659:d=0.05,adelay=35000|35000[a37];
[38:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:4.000,asetpts=PTS-STARTPTS,volume=0.85,afade=t=in:st=0:d=0.01,afade=t=out:st=3.700:d=0.3,adelay=35400|35400[a38];
[39:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:1.097,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.01,afade=t=out:st=1.047:d=0.05,adelay=37800|37800[a39];
[40:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:1.332,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.01,afade=t=out:st=1.282:d=0.05,adelay=39000|39000[a40];
[41:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:5.000,asetpts=PTS-STARTPTS,volume=0.9,afade=t=in:st=0:d=0.01,afade=t=out:st=4.700:d=0.3,adelay=40000|40000[a41];
[42:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:1.228,asetpts=PTS-STARTPTS,volume=0.7,afade=t=in:st=0:d=0.01,afade=t=out:st=1.178:d=0.05,adelay=41000|41000[a42];
[43:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:0.575,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:st=0:d=0.01,afade=t=out:st=0.525:d=0.05,adelay=42300|42300[a43];
[44:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:1.332,asetpts=PTS-STARTPTS,volume=0.8,afade=t=in:st=0:d=0.01,afade=t=out:st=1.282:d=0.05,adelay=43400|43400[a44];
[45:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:4.800,asetpts=PTS-STARTPTS,volume=0.65,afade=t=in:st=0:d=0.01,afade=t=out:st=4.500:d=0.3,adelay=45200|45200[a45];
[46:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:2.534,asetpts=PTS-STARTPTS,volume=1.0,afade=t=in:st=0:d=0.01,afade=t=out:st=2.484:d=0.05,adelay=45600|45600[a46];
[47:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:3.422,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.01,afade=t=out:st=3.372:d=0.05,adelay=46800|46800[a47];
[48:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:3.709,asetpts=PTS-STARTPTS,volume=0.8,afade=t=in:st=0:d=0.01,afade=t=out:st=3.659:d=0.05,adelay=50000|50000[a48];
[49:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:1.411,asetpts=PTS-STARTPTS,volume=1.0,afade=t=in:st=0:d=0.01,afade=t=out:st=1.361:d=0.05,adelay=50000|50000[a49];
[50:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:3.030,asetpts=PTS-STARTPTS,volume=0.4,afade=t=in:st=0:d=0.01,afade=t=out:st=2.980:d=0.05,adelay=51300|51300[a50];
[51:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:2.038,asetpts=PTS-STARTPTS,volume=0.5,afade=t=in:st=0:d=0.01,afade=t=out:st=1.988:d=0.05,adelay=2960|2960[a51];
[52:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:0.601,asetpts=PTS-STARTPTS,volume=0.7,afade=t=in:st=0:d=0.01,afade=t=out:st=0.551:d=0.05,adelay=29700|29700[a52];
[53:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:2.038,asetpts=PTS-STARTPTS,volume=1.0,afade=t=in:st=0:d=0.01,afade=t=out:st=1.988:d=0.05,adelay=32960|32960[a53];
[54:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:0.601,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.01,afade=t=out:st=0.551:d=0.05,adelay=44700|44700[a54];
[55:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:2.038,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.01,afade=t=out:st=1.988:d=0.05,adelay=47960|47960[a55];
[56:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:0.601,asetpts=PTS-STARTPTS,volume=0.5,afade=t=in:st=0:d=0.01,afade=t=out:st=0.551:d=0.05,adelay=54700|54700[a56];
[a0][a1][a2][a3][a4][a5][a6][a7][a8][a9][a10][a11][a12][a13][a14][a15][a16][a17][a18][a19][a20][a21][a22][a23][a24][a25][a26][a27][a28][a29][a30][a31][a32][a33][a34][a35][a36][a37][a38][a39][a40][a41][a42][a43][a44][a45][a46][a47][a48][a49][a50][a51][a52][a53][a54][a55][a56]amix=inputs=57:normalize=0:dropout_transition=0,apad=whole_dur=60,atrim=0:60,asetpts=PTS-STARTPTS,highpass=f=30,alimiter=limit=0.66:attack=2:release=60:level=false,equalizer=f=2500:t=q:w=1.2:g=-3,equalizer=f=1200:t=q:w=1:g=-1.5[mix]
EOF
INPUTS=(
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/waves.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/cc0/distant-bonfire-fire-crackling-01.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/cc0/horror-wind-whisper-04.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/cc0/gentle-fire-crackling-01.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/cc0/night-ambience-01.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/naval.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/seagulls.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/cc0/flood-water-rush-01.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/cc0/blizzard-wind-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/siege.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/crowd.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/seagulls.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/cc0/tension-drone-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/horror-heartbeat-34.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/hollow-metallic-dark-horror-drone-01.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/cc0/war-drum-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/choir-aah-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/choir-aah-03.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/angelic-choir-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/angelic-choir-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/logo-reveal-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/cinematic-boom-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/wounded.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rock-crumbling-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/marching-footsteps-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/angry-crowd-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rope-release-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/arrow-flyby-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/chainmail-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-impact-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rowing-oar-stroke-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rowing-oar-stroke-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/crowd.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rope-release-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/chainmail-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/cinematic-boom-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rope-release-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/cinematic-boom-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/warcry.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/arrow-flyby-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/body-fall-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/swords.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/chainmail-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/knife-stab-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/body-fall-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/crowd-chant-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/growth-e057320c8700f40cfd73f19f-retry.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rock-crumbling-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/cinematic-boom-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/reveal-impact-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/dun-dun-dun-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/transition-riser-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-whoosh-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/growth-a673083d0564c391f4589f14-part-1-v1.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-whoosh-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/transition-riser-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-whoosh-01.mp3"
)
# pass 1: measure
MEAS=$(ffmpeg -hide_banner -nostats "${INPUTS[@]}" -filter_complex "$FC;[mix]loudnorm=I=-20:TP=-2.5:LRA=20:print_format=json[o]" -map "[o]" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$MEAS" | python3 -c "import sys,json;print(json.load(sys.stdin)['$1'])"; }
MI=$(g input_i); MTP=$(g input_tp); MLRA=$(g input_lra); MTH=$(g input_thresh); OFF=$(g target_offset)
echo "pass1: I=$MI TP=$MTP LRA=$MLRA thresh=$MTH offset=$OFF"
# pass 2: render (linear normalization), 48 kHz stereo, exactly 60.0 s
ffmpeg -hide_banner -y -nostats "${INPUTS[@]}" -filter_complex   "$FC;[mix]loudnorm=I=-20:TP=-2.5:LRA=20:measured_I=$MI:measured_TP=$MTP:measured_LRA=$MLRA:measured_thresh=$MTH:offset=$OFF:linear=true:print_format=summary,aresample=48000,asetpts=N/SR/TB,apad=whole_dur=60,atrim=end_sample=2880000[o]"   -map "[o]" -ar 48000 -ac 2 -c:a pcm_s24le "$OUT"
