// WebServer.cs | dsh-agent | desktop_host | minimal static + audio API server for the standalone gallery exe
using System;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;

namespace ThornSinGallery.Desktop
{
    public sealed class WebServer
    {
        private readonly HttpListener _listener = new HttpListener();
        private readonly string _root;
        private readonly string _audio;
        private Thread _thread;

        private static readonly Dictionary<string, string> Mime = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
        {
            { ".html", "text/html; charset=utf-8" },
            { ".js", "text/javascript; charset=utf-8" },
            { ".css", "text/css; charset=utf-8" },
            { ".json", "application/json; charset=utf-8" },
            { ".png", "image/png" },
            { ".jpg", "image/jpeg" },
            { ".svg", "image/svg+xml" },
            { ".ico", "image/x-icon" },
            { ".wav", "audio/wav" }
        };

        public int Port { get; private set; }

        public WebServer(string root, string audio)
        {
            _root = Path.GetFullPath(root);
            _audio = Path.GetFullPath(audio);
        }

        public void Start()
        {
            Port = FindFreePort();
            _listener.Prefixes.Add($"http://127.0.0.1:{Port}/");
            _listener.Start();
            _thread = new Thread(Loop) { IsBackground = true };
            _thread.Start();
        }

        private static int FindFreePort()
        {
            var l = new TcpListener(IPAddress.Loopback, 0);
            l.Start();
            int port = ((IPEndPoint)l.LocalEndpoint).Port;
            l.Stop();
            return port;
        }

        public string BaseUrl => $"http://127.0.0.1:{Port}";

        private void Loop()
        {
            while (_listener.IsListening)
            {
                HttpListenerContext ctx;
                try { ctx = _listener.GetContext(); }
                catch { break; }
                try { Handle(ctx); }
                catch { try { ctx.Response.StatusCode = 500; ctx.Response.Close(); } catch { } }
            }
        }

        private void Handle(HttpListenerContext ctx)
        {
            string path = Uri.UnescapeDataString(ctx.Request.Url.AbsolutePath);
            if (string.IsNullOrEmpty(path) || path == "/") path = "/index.html";

            if (path.StartsWith("/api/audio"))
            {
                string kind = ctx.Request.QueryString["kind"] ?? "mus";
                if (kind != "mus" && kind != "voc" && kind != "sfx")
                {
                    ctx.Response.StatusCode = 400;
                    ctx.Response.Close();
                    return;
                }
                var files = new List<string>();
                string dir = Path.Combine(_audio, kind);
                if (Directory.Exists(dir))
                {
                    foreach (var f in Directory.GetFiles(dir, "*.wav")) files.Add(Path.GetFileName(f));
                    files.Sort(StringComparer.OrdinalIgnoreCase);
                }
                byte[] payload = Encoding.UTF8.GetBytes("[" + string.Join(",", files.ConvertAll(JsonEscape)) + "]");
                ctx.Response.ContentType = "application/json; charset=utf-8";
                ctx.Response.OutputStream.Write(payload, 0, payload.Length);
                ctx.Response.Close();
                return;
            }

            string file;
            if (path.StartsWith("/audio/"))
            {
                file = SafeJoin(_audio, path.Substring("/audio/".Length));
            }
            else
            {
                file = SafeJoin(_root, path.TrimStart('/'));
            }
            if (file == null || !File.Exists(file))
            {
                ctx.Response.StatusCode = 404;
                ctx.Response.Close();
                return;
            }
            byte[] data = File.ReadAllBytes(file);
            string ext = Path.GetExtension(file) ?? "";
            ctx.Response.ContentType = Mime.TryGetValue(ext, out var m) ? m : "application/octet-stream";
            ctx.Response.ContentLength64 = data.Length;
            ctx.Response.OutputStream.Write(data, 0, data.Length);
            ctx.Response.Close();
        }

        private static string JsonEscape(string s)
        {
            var sb = new StringBuilder("\"");
            foreach (char c in s)
            {
                if (c == '"' || c == '\\') sb.Append('\\').Append(c);
                else if (c < ' ') sb.Append(' ');
                else sb.Append(c);
            }
            return sb.Append('"').ToString();
        }

        private static string SafeJoin(string root, string rel)
        {
            string full = Path.GetFullPath(Path.Combine(root, rel));
            return full.StartsWith(root, StringComparison.OrdinalIgnoreCase) ? full : null;
        }
    }
}
