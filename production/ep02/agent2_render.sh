#!/usr/bin/env bash
# Agent 2 (Sound Designer) - ep02 "الإغارة الأولى" sound bed render. 2-pass EBU R128 loudnorm to -20 LUFS / TP <= -2 dBTP.
# Viral structure: frame-0 boom + battle din (H), hard silence 3.0-3.4, whoosh+punch 13.2/28.2/43.2, drop to drone+heartbeat at 48.0, end-card sting 53.0.
# جميع الحقوق محفوظة © مؤسسة قمت – د. رجب البربار
set -euo pipefail
OUT="/home/user/koksidopolo-studio/production/ep02/agent2_sound_bed.wav"
read -r -d '' FC <<'EOF' || true
[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:3.000,asetpts=PTS-STARTPTS,volume=0.75,afade=t=in:st=0:d=0.005,afade=t=out:st=2.970:d=0.03,adelay=0|0[a0];
[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=2.400:5.400,asetpts=PTS-STARTPTS,volume=1.6,afade=t=in:st=0:d=0.005,afade=t=out:st=2.970:d=0.03,adelay=0|0[a1];
[2:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:3.000,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.005,afade=t=out:st=2.970:d=0.03,adelay=0|0[a2];
[3:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:5.600,asetpts=PTS-STARTPTS,volume=0.35,afade=t=in:st=0:d=0.6,afade=t=out:st=4.600:d=1.0,adelay=3400|3400[a3];
[4:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:20.100,asetpts=PTS-STARTPTS,volume=0.4,afade=t=in:st=0:d=0.8,afade=t=out:st=19.100:d=1.0,adelay=3400|3400[a4];
[5:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:5.100,asetpts=PTS-STARTPTS,volume=0.25,afade=t=in:st=0:d=0.8,afade=t=out:st=4.300:d=0.8,adelay=3400|3400[a5];
[6:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:15.500,asetpts=PTS-STARTPTS,volume=0.85,afade=t=in:st=0:d=0.3,afade=t=out:st=14.700:d=0.8,adelay=8000|8000[a6];
[7:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:25.000,asetpts=PTS-STARTPTS,volume=0.3,afade=t=in:st=0:d=0.6,afade=t=out:st=24.400:d=0.6,adelay=8000|8000[a7];
[8:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:15.500,asetpts=PTS-STARTPTS,volume=0.4,afade=t=in:st=0:d=0.6,afade=t=out:st=14.700:d=0.8,adelay=18000|18000[a8];
[9:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:20.200,asetpts=PTS-STARTPTS,volume='0.18+0.30*t/20.2':eval=frame,afade=t=in:st=0:d=0.5,afade=t=out:st=19.800:d=0.4,adelay=23000|23000[a9];
[10:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=2.400:22.600,asetpts=PTS-STARTPTS,volume=1.3,afade=t=in:st=0:d=0.5,afade=t=out:st=19.800:d=0.4,adelay=23000|23000[a10];
[11:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:15.000,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:st=0:d=0.5,afade=t=out:st=14.970:d=0.03,adelay=33000|33000[a11];
[12:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:5.000,asetpts=PTS-STARTPTS,volume=0.7,afade=t=in:st=0:d=0.05,afade=t=out:st=4.970:d=0.03,adelay=43000|43000[a12];
[13:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:4.800,asetpts=PTS-STARTPTS,volume=0.95,afade=t=in:st=0:d=0.1,afade=t=out:st=4.770:d=0.03,adelay=43200|43200[a13];
[14:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:6.000,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.4,afade=t=out:st=5.000:d=1.0,adelay=48000|48000[a14];
[15:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:11.400,asetpts=PTS-STARTPTS,volume=0.3,afade=t=in:st=0:d=0.6,afade=t=out:st=8.900:d=2.5,adelay=48000|48000[a15];
[16:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:7.400,asetpts=PTS-STARTPTS,volume=0.3,afade=t=in:st=0:d=1.0,afade=t=out:st=4.400:d=3.0,adelay=52000|52000[a16];
[17:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:44.600,asetpts=PTS-STARTPTS,volume='0.20+0.30*t/44.6':eval=frame,afade=t=in:st=0:d=1.5,afade=t=out:st=44.550:d=0.05,adelay=3400|3400[a17];
[18:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:30.000,asetpts=PTS-STARTPTS,volume='0.30+0.60*t/30':eval=frame,afade=t=in:st=0:d=1.0,afade=t=out:st=29.950:d=0.05,adelay=18000|18000[a18];
[19:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:5.300,asetpts=PTS-STARTPTS,volume=0.35,afade=t=in:st=0:d=0.2,afade=t=out:st=4.300:d=1.0,adelay=13200|13200[a19];
[20:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:4.800,asetpts=PTS-STARTPTS,volume=0.7,afade=t=in:st=0:d=0.1,afade=t=out:st=4.750:d=0.05,adelay=43200|43200[a20];
[21:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:6.000,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:st=0:d=0.05,afade=t=out:st=5.000:d=1.0,adelay=48000|48000[a21];
[22:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:11.400,asetpts=PTS-STARTPTS,volume=0.4,afade=t=in:st=0:d=0.05,afade=t=out:st=8.400:d=3.0,adelay=48000|48000[a22];
[23:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:11.000,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.3,afade=t=out:st=8.500:d=2.5,adelay=48300|48300[a23];
[24:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:6.000,asetpts=PTS-STARTPTS,volume=0.3,afade=t=in:st=0:d=0.8,afade=t=out:st=3.500:d=2.5,adelay=53400|53400[a24];
[25:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:2.980,asetpts=PTS-STARTPTS,volume=1.0,afade=t=in:st=0:d=0.005,afade=t=out:st=2.950:d=0.03,adelay=0|0[a25];
[26:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.679,asetpts=PTS-STARTPTS,volume=0.9,afade=t=in:st=0:d=0.005,afade=t=out:st=0.629:d=0.05,adelay=0|0[a26];
[27:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:2.380,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:st=0:d=0.005,afade=t=out:st=2.350:d=0.03,adelay=600|600[a27];
[28:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:1.332,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.005,afade=t=out:st=1.282:d=0.05,adelay=1700|1700[a28];
[29:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.880,asetpts=PTS-STARTPTS,volume=0.5,afade=t=in:st=0:d=0.005,afade=t=out:st=0.850:d=0.03,adelay=2100|2100[a29];
[30:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:1.411,asetpts=PTS-STARTPTS,volume=0.5,afade=t=in:st=0:d=0.005,afade=t=out:st=1.361:d=0.05,adelay=3400|3400[a30];
[31:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:2.534,asetpts=PTS-STARTPTS,volume=0.3,afade=t=in:st=0:d=0.005,afade=t=out:st=2.484:d=0.05,adelay=4600|4600[a31];
[32:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.679,asetpts=PTS-STARTPTS,volume=0.45,afade=t=in:st=0:d=0.005,afade=t=out:st=0.629:d=0.05,adelay=6400|6400[a32];
[33:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:4.101,asetpts=PTS-STARTPTS,volume=0.9,afade=t=in:st=0:d=0.005,afade=t=out:st=4.051:d=0.05,adelay=8200|8200[a33];
[34:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:4.101,asetpts=PTS-STARTPTS,volume=0.85,afade=t=in:st=0:d=0.005,afade=t=out:st=4.051:d=0.05,adelay=10100|10100[a34];
[35:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:3.709,asetpts=PTS-STARTPTS,volume=0.4,afade=t=in:st=0:d=0.005,afade=t=out:st=3.659:d=0.05,adelay=11400|11400[a35];
[36:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.950,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.005,afade=t=out:st=0.920:d=0.03,adelay=12000|12000[a36];
[37:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.679,asetpts=PTS-STARTPTS,volume=1.0,afade=t=in:st=0:d=0.005,afade=t=out:st=0.629:d=0.05,adelay=13200|13200[a37];
[38:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:3.000,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:st=0:d=0.005,afade=t=out:st=2.970:d=0.03,adelay=13200|13200[a38];
[39:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:1.228,asetpts=PTS-STARTPTS,volume=0.5,afade=t=in:st=0:d=0.005,afade=t=out:st=1.178:d=0.05,adelay=15200|15200[a39];
[40:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:4.101,asetpts=PTS-STARTPTS,volume=0.45,afade=t=in:st=0:d=0.005,afade=t=out:st=4.051:d=0.05,adelay=16400|16400[a40];
[41:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:3.709,asetpts=PTS-STARTPTS,volume=0.9,afade=t=in:st=0:d=0.005,afade=t=out:st=3.659:d=0.05,adelay=18300|18300[a41];
[42:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:1.097,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.005,afade=t=out:st=1.047:d=0.05,adelay=19300|19300[a42];
[43:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:3.709,asetpts=PTS-STARTPTS,volume=0.7,afade=t=in:st=0:d=0.005,afade=t=out:st=3.659:d=0.05,adelay=20500|20500[a43];
[44:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:1.750,asetpts=PTS-STARTPTS,volume=0.8,afade=t=in:st=0:d=0.005,afade=t=out:st=1.720:d=0.03,adelay=21200|21200[a44];
[45:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:2.534,asetpts=PTS-STARTPTS,volume=0.8,afade=t=in:st=0:d=0.005,afade=t=out:st=2.484:d=0.05,adelay=23300|23300[a45];
[46:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.549,asetpts=PTS-STARTPTS,volume=0.9,afade=t=in:st=0:d=0.005,afade=t=out:st=0.499:d=0.05,adelay=24000|24000[a46];
[47:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.549,asetpts=PTS-STARTPTS,volume=0.7,afade=t=in:st=0:d=0.005,afade=t=out:st=0.499:d=0.05,adelay=24350|24350[a47];
[48:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:2.000,asetpts=PTS-STARTPTS,volume=0.5,afade=t=in:st=0:d=0.005,afade=t=out:st=1.970:d=0.03,adelay=25600|25600[a48];
[49:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.679,asetpts=PTS-STARTPTS,volume=1.0,afade=t=in:st=0:d=0.005,afade=t=out:st=0.629:d=0.05,adelay=28200|28200[a49];
[50:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:3.000,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.005,afade=t=out:st=2.970:d=0.03,adelay=28200|28200[a50];
[51:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:3.000,asetpts=PTS-STARTPTS,volume=0.8,afade=t=in:st=0:d=0.005,afade=t=out:st=2.970:d=0.03,adelay=28450|28450[a51];
[52:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:1.600,asetpts=PTS-STARTPTS,volume=0.4,afade=t=in:st=0:d=0.005,afade=t=out:st=1.570:d=0.03,adelay=31300|31300[a52];
[53:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.575,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.005,afade=t=out:st=0.525:d=0.05,adelay=34000|34000[a53];
[54:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:1.332,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.005,afade=t=out:st=1.282:d=0.05,adelay=34600|34600[a54];
[55:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:2.534,asetpts=PTS-STARTPTS,volume=0.75,afade=t=in:st=0:d=0.005,afade=t=out:st=2.484:d=0.05,adelay=35800|35800[a55];
[56:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:1.228,asetpts=PTS-STARTPTS,volume=0.5,afade=t=in:st=0:d=0.005,afade=t=out:st=1.178:d=0.05,adelay=37000|37000[a56];
[57:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:2.500,asetpts=PTS-STARTPTS,volume=0.45,afade=t=in:st=0:d=0.005,afade=t=out:st=2.470:d=0.03,adelay=38200|38200[a57];
[58:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:3.422,asetpts=PTS-STARTPTS,volume=0.45,afade=t=in:st=0:d=0.005,afade=t=out:st=3.372:d=0.05,adelay=39000|39000[a58];
[59:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:2.534,asetpts=PTS-STARTPTS,volume=0.85,afade=t=in:st=0:d=0.005,afade=t=out:st=2.484:d=0.05,adelay=40400|40400[a59];
[60:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.679,asetpts=PTS-STARTPTS,volume=1.0,afade=t=in:st=0:d=0.005,afade=t=out:st=0.629:d=0.05,adelay=43200|43200[a60];
[61:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:3.000,asetpts=PTS-STARTPTS,volume=0.7,afade=t=in:st=0:d=0.005,afade=t=out:st=2.970:d=0.03,adelay=43200|43200[a61];
[62:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:4.600,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:st=0:d=0.005,afade=t=out:st=4.570:d=0.03,adelay=43300|43300[a62];
[63:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:1.228,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:st=0:d=0.005,afade=t=out:st=1.178:d=0.05,adelay=45600|45600[a63];
[64:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:1.228,asetpts=PTS-STARTPTS,volume=0.3,afade=t=in:st=0:d=0.005,afade=t=out:st=1.178:d=0.05,adelay=49000|49000[a64];
[65:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:3.030,asetpts=PTS-STARTPTS,volume=0.4,afade=t=in:st=0:d=0.005,afade=t=out:st=2.980:d=0.05,adelay=49800|49800[a65];
[66:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:1.500,asetpts=PTS-STARTPTS,volume=0.2,afade=t=in:st=0:d=0.005,afade=t=out:st=1.470:d=0.03,adelay=51400|51400[a66];
[67:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:3.709,asetpts=PTS-STARTPTS,volume=0.65,afade=t=in:st=0:d=0.005,afade=t=out:st=3.659:d=0.05,adelay=53000|53000[a67];
[68:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:1.411,asetpts=PTS-STARTPTS,volume=0.5,afade=t=in:st=0:d=0.005,afade=t=out:st=1.361:d=0.05,adelay=53000|53000[a68];
[69:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:2.038,asetpts=PTS-STARTPTS,volume=0.45,afade=t=in:st=0:d=0.005,afade=t=out:st=1.988:d=0.05,adelay=5960|5960[a69];
[70:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.601,asetpts=PTS-STARTPTS,volume=0.5,afade=t=in:st=0:d=0.005,afade=t=out:st=0.551:d=0.05,adelay=7750|7750[a70];
[71:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.601,asetpts=PTS-STARTPTS,volume=0.9,afade=t=in:st=0:d=0.005,afade=t=out:st=0.551:d=0.05,adelay=12700|12700[a71];
[72:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.601,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:st=0:d=0.005,afade=t=out:st=0.551:d=0.05,adelay=17750|17750[a72];
[73:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.601,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.005,afade=t=out:st=0.551:d=0.05,adelay=22750|22750[a73];
[74:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.601,asetpts=PTS-STARTPTS,volume=1.0,afade=t=in:st=0:d=0.005,afade=t=out:st=0.551:d=0.05,adelay=27700|27700[a74];
[75:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:2.038,asetpts=PTS-STARTPTS,volume=0.85,afade=t=in:st=0:d=0.005,afade=t=out:st=1.988:d=0.05,adelay=30960|30960[a75];
[76:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.601,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.005,afade=t=out:st=0.551:d=0.05,adelay=37750|37750[a76];
[77:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:2.038,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.005,afade=t=out:st=1.988:d=0.05,adelay=40960|40960[a77];
[78:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:0.601,asetpts=PTS-STARTPTS,volume=1.0,afade=t=in:st=0:d=0.005,afade=t=out:st=0.551:d=0.05,adelay=42700|42700[a78];
[79:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:1.411,asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:st=0:d=0.005,afade=t=out:st=1.361:d=0.05,adelay=48000|48000[a79];
[80:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0.000:2.038,asetpts=PTS-STARTPTS,volume=0.7,afade=t=in:st=0:d=0.005,afade=t=out:st=1.988:d=0.05,adelay=50960|50960[a80];
[a0][a1][a2][a3][a4][a5][a6][a7][a8][a9][a10][a11][a12][a13][a14][a15][a16][a17][a18][a19][a20][a21][a22][a23][a24][a25][a26][a27][a28][a29][a30][a31][a32][a33][a34][a35][a36][a37][a38][a39][a40][a41][a42][a43][a44][a45][a46][a47][a48][a49][a50][a51][a52][a53][a54][a55][a56][a57][a58][a59][a60][a61][a62][a63][a64][a65][a66][a67][a68][a69][a70][a71][a72][a73][a74][a75][a76][a77][a78][a79][a80]amix=inputs=81:normalize=0:dropout_transition=0,apad=whole_dur=60,atrim=0:60,asetpts=PTS-STARTPTS,highpass=f=30,alimiter=limit=0.66:attack=1:release=60:level=false,equalizer=f=2500:t=q:w=1.2:g=-3,equalizer=f=1200:t=q:w=1:g=-1.5[mix]
EOF
INPUTS=(
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/crowd.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/swords.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/siege.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/night-ambience-01.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/waves.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/horror-wind-whisper-04.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/naval.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/cc0/blizzard-wind-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/flood-water-rush-01.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/crowd.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/swords.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/siege.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/crowd.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/crowd-chant-01.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/cc0/distant-bonfire-fire-crackling-01.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/cc0/horror-wind-whisper-04.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/waves.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/cc0/tension-drone-01.mp3" \
  -stream_loop -1 -i "/home/user/koksidopolo-studio/assets/sfx/cc0/war-drum-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/choir-aah-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/choir-aah-03.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/hollow-metallic-dark-horror-drone-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/tension-drone-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/horror-heartbeat-34.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/hollow-metallic-dark-horror-drone-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/cinematic-boom-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-impact-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/warcry.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/body-fall-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/chainmail-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/reveal-impact-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rope-release-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-impact-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rowing-oar-stroke-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rowing-oar-stroke-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/cinematic-boom-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rowing-oar-stroke-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-impact-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/cinematic-boom-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/chainmail-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rowing-oar-stroke-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/cinematic-boom-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/arrow-flyby-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/cinematic-boom-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rowing-oar-stroke-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rope-release-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/arrow-impact-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/arrow-impact-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/warcry.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-impact-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/cinematic-boom-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/warcry.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/cinematic-boom-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/knife-stab-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/body-fall-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/growth-e057320c8700f40cfd73f19f-retry.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/chainmail-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/audioldm/wounded.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rock-crumbling-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/growth-e057320c8700f40cfd73f19f-retry.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-impact-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/cinematic-boom-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/angry-crowd-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/chainmail-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/chainmail-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/dun-dun-dun-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/rope-release-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/cinematic-boom-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/reveal-impact-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/transition-riser-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-whoosh-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-whoosh-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-whoosh-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-whoosh-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-whoosh-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/growth-a673083d0564c391f4589f14-part-1-v1.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-whoosh-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/transition-riser-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/short-video-whoosh-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/reveal-impact-01.mp3" \
  -i "/home/user/koksidopolo-studio/assets/sfx/cc0/growth-a673083d0564c391f4589f14-part-1-v1.mp3"
)
# pass 1: measure
MEAS=$(ffmpeg -hide_banner -nostats "${INPUTS[@]}" -filter_complex "$FC;[mix]loudnorm=I=-20:TP=-2.5:LRA=20:print_format=json[o]" -map "[o]" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$MEAS" | python3 -c "import sys,json;print(json.load(sys.stdin)['$1'])"; }
MI=$(g input_i); MTP=$(g input_tp); MLRA=$(g input_lra); MTH=$(g input_thresh); OFF=$(g target_offset)
echo "pass1: I=$MI TP=$MTP LRA=$MLRA thresh=$MTH offset=$OFF"
# pass 2: render (linear normalization), 48 kHz stereo, exactly 60.000 s
ffmpeg -hide_banner -y -nostats "${INPUTS[@]}" -filter_complex "$FC;[mix]loudnorm=I=-20:TP=-2.5:LRA=20:measured_I=$MI:measured_TP=$MTP:measured_LRA=$MLRA:measured_thresh=$MTH:offset=$OFF:linear=true:print_format=summary,aresample=48000,asetpts=N/SR/TB,apad=whole_dur=60,atrim=end_sample=2880000[o]" -map "[o]" -ar 48000 -ac 2 -c:a pcm_s24le "$OUT"
