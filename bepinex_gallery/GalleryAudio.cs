// GalleryAudio.cs | dsh-agent | bepinex_gallery | WAV playback through winmm waveOut (works without Unity audio APIs)
using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;

namespace ThornSinGallery
{
    /// <summary>Plays PCM16 WAV files by handing raw buffers to winmm waveOut; supports looping music and a few one-shots.</summary>
    public class GalleryAudio
    {
        public static GalleryAudio Instance;
        public static string Root;
        public static System.Action<string> LogInfo;
        public static void Note(string msg) { try { if (LogInfo != null) LogInfo(msg); } catch { } }

        [StructLayout(LayoutKind.Sequential, Pack = 2)]
        private struct WAVEFORMATEX
        {
            public ushort wFormatTag;
            public ushort nChannels;
            public uint nSamplesPerSec;
            public uint nAvgBytesPerSec;
            public ushort nBlockAlign;
            public ushort wBitsPerSample;
            public ushort cbSize;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct WAVEHDR
        {
            public IntPtr lpData;
            public uint dwBufferLength;
            public uint dwBytesRecorded;
            public IntPtr dwUser;
            public uint dwFlags;
            public uint dwLoops;
            public IntPtr lpNext;
            public IntPtr reserved;
        }

        private const uint WAVE_MAPPER = 0xFFFFFFFF;
        private const uint WHDR_DONE = 0x00000001;
        private const uint WHDR_PREPARED = 0x00000002;

        [DllImport("winmm.dll", CharSet = CharSet.Unicode)]
        private static extern uint waveOutOpen(out IntPtr hwo, uint uDeviceID, ref WAVEFORMATEX pwfx, IntPtr dwCallback, IntPtr dwInstance, uint fdwOpen);
        [DllImport("winmm.dll")] private static extern uint waveOutPrepareHeader(IntPtr hwo, IntPtr pwh, uint cbwh);
        [DllImport("winmm.dll")] private static extern uint waveOutWrite(IntPtr hwo, IntPtr pwh, uint cbwh);
        [DllImport("winmm.dll")] private static extern uint waveOutUnprepareHeader(IntPtr hwo, IntPtr pwh, uint cbwh);
        [DllImport("winmm.dll")] private static extern uint waveOutClose(IntPtr hwo);
        [DllImport("winmm.dll")] private static extern uint waveOutSetVolume(IntPtr hwo, uint dwVolume);
        [DllImport("winmm.dll")] private static extern uint waveOutReset(IntPtr hwo);

        private sealed class Clip
        {
            public IntPtr Hwo;
            public IntPtr Hdr;
            public IntPtr Data;
            public bool Loop;
            public string Name;
            public bool Done;
        }

        private readonly List<Clip> _clips = new List<Clip>();
        public string CurrentMusic = "";
        public bool Muted;

        public static void Init(UnityEngine.GameObject host)
        {
            if (Instance != null) return;
            var ga = new GalleryAudio();
            Instance = ga;
            try
            {
                string env = Environment.GetEnvironmentVariable("GALLERY_AUDIO_DIR");
                Root = string.IsNullOrEmpty(env) ? @"D:\111\game\ThornSin\ThornSinGallery\tools\audio_out" : env;
            }
            catch { Root = @"D:\111\game\ThornSin\ThornSinGallery\tools\audio_out"; }
            Note("[GalleryAudio] waveOut ready root=" + Root);
        }

        public static string[] List(string kind)
        {
            try
            {
                string dir = Path.Combine(Root, kind);
                if (!Directory.Exists(dir)) return new string[0];
                string[] files = Directory.GetFiles(dir, "*.wav");
                Array.Sort(files, StringComparer.OrdinalIgnoreCase);
                return files;
            }
            catch { return new string[0]; }
        }

        public void ToggleMute()
        {
            Muted = !Muted;
            uint vol = Muted ? 0u : 0xFFFFFFFFu;
            foreach (var c in _clips) { try { waveOutSetVolume(c.Hwo, vol); } catch { } }
            Note("[GalleryAudio] mute=" + Muted);
        }

        public void Stop()
        {
            foreach (var c in _clips) Release(c);
            _clips.Clear();
            CurrentMusic = "";
            Note("[GalleryAudio] stopped");
        }

        public static string MusicFor(string groupName)
        {
            string[] files = List("mus");
            if (files.Length == 0) return null;
            string g = (groupName ?? "").ToLowerInvariant();
            string key = "stage02_loop";
            if (g.Contains("shop")) key = "shop";
            else if (g.Contains("boss_04")) key = "boss";
            else if (g.Contains("remember")) key = "memory";
            else if (g.StartsWith("cg/")) key = "cg_defeated";
            else if (g.StartsWith("player/")) key = "home_normal";
            for (int i = 0; i < files.Length; i++)
            {
                string n = Path.GetFileName(files[i]).ToLowerInvariant();
                if (n.Contains(key)) return files[i];
            }
            return files[0];
        }

        public void PlayMusic(string path)
        {
            if (string.IsNullOrEmpty(path)) return;
            if (CurrentMusic == path && AnyMusicPlaying()) return;
            StopMusicOnly();
            CurrentMusic = path;
            if (Play(path, true)) Note("[GalleryAudio] music start " + Path.GetFileName(path));
        }

        public string PlayNamed(string mustContain, string kind)
        {
            try
            {
                if (string.IsNullOrEmpty(mustContain)) return null;
                string[] files = List(string.IsNullOrEmpty(kind) ? "sfx" : kind);
                if (files == null || files.Length == 0) return null;
                string hit = null;
                string needle = mustContain.ToLower();
                for (int i = 0; i < files.Length; i++)
                {
                    string f = files[i];
                    if (f == null) continue;
                    string low = f.ToLower();
                    if (low.IndexOf(needle) >= 0) { hit = f; break; }
                }
                if (hit == null) return null;
                PlayEffect(hit);
                Note("sfx.play " + hit);
                return hit;
            }
            catch { return null; }
        }

        public void PlayEffect(string path)
        {
            if (string.IsNullOrEmpty(path)) return;
            if (Play(path, false)) Note("[GalleryAudio] effect " + Path.GetFileName(path));
        }

        private bool AnyMusicPlaying()
        {
            foreach (var c in _clips) if (c.Loop && !c.Done) return true;
            return false;
        }

        private void StopMusicOnly()
        {
            for (int i = _clips.Count - 1; i >= 0; i--)
            {
                if (!_clips[i].Loop) continue;
                Release(_clips[i]);
                _clips.RemoveAt(i);
            }
        }

        /// <summary>Called from GalleryBehaviour.Update each frame.</summary>
        public void Poll()
        {
            for (int i = _clips.Count - 1; i >= 0; i--)
            {
                var c = _clips[i];
                if (c.Done) { Release(c); _clips.RemoveAt(i); continue; }
                try
                {
                    var hdr = (WAVEHDR)Marshal.PtrToStructure(c.Hdr, typeof(WAVEHDR));
                    if ((hdr.dwFlags & WHDR_DONE) != 0) { c.Done = true; }
                }
                catch { c.Done = true; }
            }
        }

        private bool Play(string path, bool loop)
        {
            try
            {
                byte[] wav = File.ReadAllBytes(path);
                int channels = 2, rate = 44100, bits = 16;
                int dataOffset = -1, dataLength = 0;
                if (wav.Length < 44) return false;
                int pos = 12;
                while (pos + 8 <= wav.Length)
                {
                    int size = BitConverter.ToInt32(wav, pos + 4);
                    string id = "" + (char)wav[pos] + (char)wav[pos + 1] + (char)wav[pos + 2] + (char)wav[pos + 3];
                    if (id == "fmt ")
                    {
                        channels = BitConverter.ToInt16(wav, pos + 10);
                        rate = BitConverter.ToInt32(wav, pos + 12);
                        bits = BitConverter.ToInt16(wav, pos + 22);
                    }
                    else if (id == "data")
                    {
                        dataOffset = pos + 8;
                        dataLength = size;
                        if (dataOffset + dataLength > wav.Length) dataLength = wav.Length - dataOffset;
                        break;
                    }
                    pos += 8 + size + (size & 1);
                }
                if (dataOffset < 0 || dataLength <= 0) { Note("[GalleryAudio] bad wav " + Path.GetFileName(path)); return false; }

                var fmt = new WAVEFORMATEX
                {
                    wFormatTag = 1,
                    nChannels = (ushort)channels,
                    nSamplesPerSec = (uint)rate,
                    nBlockAlign = (ushort)(channels * bits / 8),
                    wBitsPerSample = (ushort)bits,
                    cbSize = 0
                };
                fmt.nAvgBytesPerSec = fmt.nSamplesPerSec * fmt.nBlockAlign;

                IntPtr hwo;
                uint r = waveOutOpen(out hwo, WAVE_MAPPER, ref fmt, IntPtr.Zero, IntPtr.Zero, 0);
                if (r != 0) { Note("[GalleryAudio] open.ERR code=" + r); return false; }

                IntPtr data = Marshal.AllocHGlobal(dataLength);
                Marshal.Copy(wav, dataOffset, data, dataLength);
                IntPtr hdr = Marshal.AllocHGlobal(Marshal.SizeOf(typeof(WAVEHDR)));
                var wh = new WAVEHDR
                {
                    lpData = data,
                    dwBufferLength = (uint)dataLength,
                    dwLoops = loop ? 0xFFFFFFFFu : 1u,
                    dwFlags = 0
                };
                Marshal.StructureToPtr(wh, hdr, false);
                if (waveOutPrepareHeader(hwo, hdr, (uint)Marshal.SizeOf(typeof(WAVEHDR))) != 0) { Note("[GalleryAudio] prep.ERR"); return false; }
                if (waveOutWrite(hwo, hdr, (uint)Marshal.SizeOf(typeof(WAVEHDR))) != 0) { Note("[GalleryAudio] write.ERR"); return false; }

                _clips.Add(new Clip { Hwo = hwo, Hdr = hdr, Data = data, Loop = loop, Name = Path.GetFileName(path) });
                if (Muted) waveOutSetVolume(hwo, 0u);
                Note("[GalleryAudio] play ok " + Path.GetFileName(path) + " ch=" + channels + " rate=" + rate + " loops=" + (loop ? "inf" : "1"));
                return true;
            }
            catch (Exception e)
            {
                Note("[GalleryAudio] play.EXC " + e);
                return false;
            }
        }

        private void Release(Clip c)
        {
            try { waveOutReset(c.Hwo); } catch { }
            try { waveOutUnprepareHeader(c.Hwo, c.Hdr, (uint)Marshal.SizeOf(typeof(WAVEHDR))); } catch { }
            try { waveOutClose(c.Hwo); } catch { }
            try { Marshal.FreeHGlobal(c.Hdr); } catch { }
            try { Marshal.FreeHGlobal(c.Data); } catch { }
        }
    }
}
