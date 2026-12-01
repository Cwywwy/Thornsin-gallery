// MainForm.cs | dsh-agent | desktop_host | WinForms host with a WebView2 filling the window
using System;
using System.Drawing;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

namespace ThornSinGallery.Desktop
{
    public sealed class MainForm : Form
    {
        private readonly WebView2 _web;

        public MainForm(string url)
        {
            Text = "ThornSin Gallery";
            AutoScaleMode = AutoScaleMode.None;
            StartPosition = FormStartPosition.CenterScreen;
            MinimumSize = new Size(1100, 700);
            BackColor = Color.FromArgb(11, 13, 18);
            Width = 1800;
            Height = 1100;

            _web = new WebView2 { Dock = DockStyle.Fill, DefaultBackgroundColor = BackColor };
            Controls.Add(_web);
            Load += async (_, __) =>
            {
                try
                {
                    var env = await CoreWebView2Environment.CreateAsync(null, null, null);
                    await _web.EnsureCoreWebView2Async(env);
                    _web.CoreWebView2.Settings.AreDevToolsEnabled = false;
                    _web.CoreWebView2.Settings.IsStatusBarEnabled = false;
                    _web.Source = new Uri(url);
                }
                catch (Exception e)
                {
                    MessageBox.Show("WebView2 初始化失败：" + e.Message + "\n请安装 Microsoft Edge WebView2 Runtime。", "ThornSin Gallery", MessageBoxButtons.OK, MessageBoxIcon.Error);
                }
            };
        }
    }
}
