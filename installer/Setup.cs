using System;
using System.IO;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Windows.Forms;

internal static class Setup
{
    [STAThread]
    private static void Main()
    {
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);

        try
        {
            string installDirectory = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "Programs", "SoboLoader");
            string startMenuDirectory = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData),
                "Microsoft", "Windows", "Start Menu", "Programs");

            Directory.CreateDirectory(installDirectory);
            Directory.CreateDirectory(startMenuDirectory);

            string managerPath = Path.Combine(installDirectory, "SoboLoader.exe");
            CopyResource("SoboLoaderExe", managerPath);
            CopyResource("SoboLoaderModPackage", Path.Combine(installDirectory, "SoboLoader-0.2.0.zip"));
            CreateShortcut(Path.Combine(startMenuDirectory, "SoboLoader.lnk"), managerPath, installDirectory);

            bool german = GameLanguageIsGerman();
            string message = german
                ? "SoboLoader wurde installiert und das Mods-Menü eingerichtet.\r\n\r\nStarte sobosuba neu, damit der neue Menüpunkt erscheint."
                : "SoboLoader was installed and the Mods menu was set up.\r\n\r\nRestart sobosuba to see the new menu button.";
            MessageBox.Show(message, "SoboLoader Setup", MessageBoxButtons.OK, MessageBoxIcon.Information);
            System.Diagnostics.Process.Start(managerPath, "--setup");
        }
        catch (Exception error)
        {
            MessageBox.Show(error.Message, "SoboLoader Setup", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }

    private static void CopyResource(string resourceName, string destination)
    {
        using (Stream input = Assembly.GetExecutingAssembly().GetManifestResourceStream(resourceName))
        {
            if (input == null)
                throw new InvalidOperationException("Installer payload is missing: " + resourceName);
            using (FileStream output = new FileStream(destination, FileMode.Create, FileAccess.Write))
                input.CopyTo(output);
        }
    }

    private static bool GameLanguageIsGerman()
    {
        string appData = Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData);
        string languageFile = Path.Combine(appData, "Godot", "app_userdata", "sobosuba", "modloader", "game_language.txt");
        return File.Exists(languageFile) && File.ReadAllText(languageFile).Trim().StartsWith("de", StringComparison.OrdinalIgnoreCase);
    }

    private static void CreateShortcut(string shortcutPath, string targetPath, string workingDirectory)
    {
        Type shellType = Type.GetTypeFromProgID("WScript.Shell");
        if (shellType == null)
            return;

        object shell = Activator.CreateInstance(shellType);
        object shortcut = shellType.InvokeMember("CreateShortcut", BindingFlags.InvokeMethod, null, shell, new object[] { shortcutPath });
        Type shortcutType = shortcut.GetType();
        shortcutType.InvokeMember("TargetPath", BindingFlags.SetProperty, null, shortcut, new object[] { targetPath });
        shortcutType.InvokeMember("WorkingDirectory", BindingFlags.SetProperty, null, shortcut, new object[] { workingDirectory });
        shortcutType.InvokeMember("Description", BindingFlags.SetProperty, null, shortcut, new object[] { "Mod manager for sobosuba" });
        shortcutType.InvokeMember("Save", BindingFlags.InvokeMethod, null, shortcut, new object[0]);

        Marshal.FinalReleaseComObject(shortcut);
        Marshal.FinalReleaseComObject(shell);
    }
}

