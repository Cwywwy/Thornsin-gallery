// Program.cs | dsh-agent | desktop_host | entry point: locate assets, start local server, show WebView2 window
using System;
using System.IO;
using System.Windows.Forms;

namespace ThornSinGallery.Desktop
{
    internal static class Program
    {
        [STAThread]
        private static void Main()
        {
            string baseDir = AppContext.BaseDirectory;
            string webRoot = Path.Combine(baseDir, "web_gallery");
            string audioDir = Path.Combine(baseDir, "audio_out");

            if (!Directory.Exists(webRoot))
            {
                // dev layout: desktop_host\bin\... -> repo root
                string repo = Path.GetFullPath(Path.Combine(baseDir, "..", "..", "..", ".."));
                webRoot = Path.Combine(repo, "web_gallery");
                audioDir = Path.Combine(repo, "tools", "audio_out");
            }
            if (!Directory.Exists(webRoot))
            {
                MessageBox.Show("找不到 web_gallery 目录。请把 web_gallery 放在本程序同级目录。", "ThornSin Gallery", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return;
            }

            var server = new WebServer(webRoot, audioDir);
            server.Start();
            string page = Environment.GetCommandLineArgs().Length > 1 && Environment.GetCommandLineArgs()[1] == "audio" ? "/audio.html" : "/index.html";

            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new MainForm(server.BaseUrl + page));
        }
    }
}
