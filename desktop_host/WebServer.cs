// WebServer.cs | dsh-agent | desktop_host | minimal static + audio/combo API server for the standalone gallery exe
using System;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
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
            { ".wav", "audio/wav" },
            { ".atlas", "text/plain; charset=utf-8" }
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

        private void NoCache(HttpListenerContext ctx)
        {
            ctx.Response.Headers["Cache-Control"] = "no-store, no-cache, must-revalidate";
            ctx.Response.Headers["Pragma"] = "no-cache";
            ctx.Response.Headers["Expires"] = "0";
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
                NoCache(ctx);
                ctx.Response.ContentType = "application/json; charset=utf-8";
                ctx.Response.OutputStream.Write(payload, 0, payload.Length);
                ctx.Response.Close();
                return;
            }

            if (path.StartsWith("/api/combo"))
            {
                HandleCombo(ctx);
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
            NoCache(ctx);
            ctx.Response.ContentType = Mime.TryGetValue(ext, out var m) ? m : "application/octet-stream";
            ctx.Response.ContentLength64 = data.Length;
            ctx.Response.OutputStream.Write(data, 0, data.Length);
            ctx.Response.Close();
        }

        /// <summary>GET /api/combo?id=&lt;itemId&gt;&amp;p=cat:opt,cat2:opt2  ->  { "url": "data/_combo/xxx.json" }</summary>
        private void HandleCombo(HttpListenerContext ctx)
        {
            string id = ctx.Request.QueryString["id"];
            string picksRaw = ctx.Request.QueryString["p"] ?? "";
            if (string.IsNullOrEmpty(id))
            {
                ctx.Response.StatusCode = 400;
                ctx.Response.Close();
                return;
            }

            string itemDir = SafeJoin(Path.Combine(_root, "data", "spine"), id);
            string metaPath = itemDir == null ? null : Path.Combine(itemDir, "skins.json");
            string basePath = itemDir == null ? null : Path.Combine(itemDir, "skeleton.json");
            string comboPath = itemDir == null ? null : Path.Combine(itemDir, "skeleton.combo.json");

            string startPath = File.Exists(comboPath) ? comboPath : basePath;
            if (startPath == null || !File.Exists(startPath) || metaPath == null || !File.Exists(metaPath))
            {
                ctx.Response.StatusCode = 404;
                ctx.Response.Close();
                return;
            }

            JsonNode root = JsonNode.Parse(File.ReadAllText(startPath, Encoding.UTF8));
            JsonNode meta = JsonNode.Parse(File.ReadAllText(metaPath, Encoding.UTF8));
            var merged = MergeCombo(root, meta, picksRaw);

            string outDir = Path.Combine(_root, "data", "_combo");
            Directory.CreateDirectory(outDir);
            string key = id + (picksRaw.Length > 0 ? "_" + picksRaw.Replace(':', '-').Replace(',', '_') : "");
            foreach (char c in Path.GetInvalidFileNameChars()) key = key.Replace(c, '_');
            string outFile = Path.Combine(outDir, key + ".json");
            File.WriteAllText(outFile, merged.ToJsonString(new JsonSerializerOptions { WriteIndented = false }), Encoding.UTF8);

            byte[] payload = Encoding.UTF8.GetBytes("{\"url\":\"data/_combo/" + key + ".json\"}");
            NoCache(ctx);
            ctx.Response.ContentType = "application/json; charset=utf-8";
            ctx.Response.OutputStream.Write(payload, 0, payload.Length);
            ctx.Response.Close();
        }


        private static JsonNode DeepCopy(JsonNode node)
        {
            return node == null ? null : JsonNode.Parse(node.ToJsonString());
        }

        private static JsonNode SkinAttachments(JsonNode skins, string name)
        {
            if (skins is JsonArray arr)
            {
                foreach (var s in arr)
                {
                    if (s is JsonObject obj && (string)obj["name"] == name) return obj["attachments"];
                }
                return null;
            }
            if (skins is JsonObject map && map[name] is JsonObject skin) return skin["attachments"];
            return null;
        }

        private static JsonNode MergeCombo(JsonNode root, JsonNode meta, string picksRaw)
        {
            var picks = new Dictionary<string, string>(StringComparer.Ordinal);
            foreach (var pair in picksRaw.Split(new[] { ',' }, StringSplitOptions.RemoveEmptyEntries))
            {
                int idx = pair.IndexOf(':');
                if (idx > 0) picks[pair.Substring(0, idx)] = pair.Substring(idx + 1);
            }

            JsonNode skins = root["skins"];
            var combo = new JsonObject();
            var slots = new Dictionary<string, JsonObject>(StringComparer.Ordinal);

            void AddSkin(string name)
            {
                var att = SkinAttachments(skins, name);
                if (att is not JsonObject attObj) return;
                foreach (var slotPair in attObj)
                {
                    if (slotPair.Value is not JsonObject atts) continue;
                    if (!slots.TryGetValue(slotPair.Key, out var target))
                    {
                        target = new JsonObject();
                        slots[slotPair.Key] = target;
                        combo[slotPair.Key] = target;
                    }
                    foreach (var a in atts) target[a.Key] = DeepCopy(a.Value);
                }
            }

            AddSkin("default");
            AddSkin("skin-base");
            AddSkin("_fullskin/_origin");

            var cats = meta["categories"] as JsonArray;
            string baseSkin = meta["combo"] is JsonNode cn ? (string)cn : "gallery.combo";
            if (cats != null)
            {
                foreach (var c in cats)
                {
                    if (c is not JsonObject cat) continue;
                    string catName = (string)cat["name"];
                    string pick = picks.TryGetValue(catName, out var p) ? p : (string)cat["pick"];
                    if (string.IsNullOrEmpty(pick)) continue;
                    AddSkin(catName + "/" + pick);
                }
            }

            if (skins is JsonArray array)
            {
                for (int i = array.Count - 1; i >= 0; i--)
                {
                    if (array[i] is JsonObject o && (string)o["name"] == baseSkin) array.RemoveAt(i);
                }
                array.Add(new JsonObject { ["name"] = baseSkin, ["attachments"] = combo });
            }
            else if (skins is JsonObject map)
            {
                map[baseSkin] = new JsonObject { ["attachments"] = combo };
            }
            return root;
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
            string rootFull = Path.GetFullPath(root);
            return full.StartsWith(rootFull, StringComparison.OrdinalIgnoreCase) ? full : null;
        }
    }
}
