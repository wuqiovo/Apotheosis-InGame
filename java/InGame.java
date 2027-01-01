package io.github.wuqiovo.ingame;

import com.evacipated.cardcrawl.modthespire.lib.SpirePatch;
import com.megacrit.cardcrawl.core.Settings;
import com.megacrit.cardcrawl.dungeons.AbstractDungeon;
import java.lang.ref.WeakReference;
import java.net.DatagramSocket;
import java.net.InetAddress;
import java.util.HashMap;
import java.net.URL;
import java.nio.charset.Charset;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

public final class InGame {
    private static int port;
    private static Path root;

    // ModTheSpire transforms classes, so their CodeSource can point to the loader.
    private static Path locate() throws Exception {
        Object[] mods = (Object[])Class.forName("com.evacipated.cardcrawl.modthespire.Loader")
                .getField("MODINFOS").get(null);
        for (Object mod : mods) {
            if ("selfstsbridge".equals(mod.getClass().getField("ID").get(mod))) {
                URL jar = (URL)mod.getClass().getField("jarURL").get(mod);
                return Paths.get(jar.toURI()).getParent().resolve("Apotheosis-InGame.data");
            }
        }
        throw new IllegalStateException("Apotheosis InGame: cannot locate mod directory");
    }

    private static Path python() {
        Path win = root.resolve("python/python.exe");
        return Files.isRegularFile(win) ? win : root.resolve("python/bin/python3");
    }

    @SpirePatch(cls="communicationmod.CommunicationMod", method="initialize")
    public static class Setup {
        public static void Prefix() throws Exception {
            root = locate();
            if (!Files.isRegularFile(python()) || !Files.isRegularFile(root.resolve("fields.json"))) {
                throw new IllegalStateException("Apotheosis InGame: run the installer again: " + root);
            }
            try (DatagramSocket s = new DatagramSocket(0, InetAddress.getByName("127.0.0.1"))) {
                port = s.getLocalPort();
            }
            System.setProperty("selfsts.hud.port", String.valueOf(port));
            System.setProperty("selfsts.autoplay", "off");
            System.setProperty("selfsts.canon.fields", root.resolve("fields.json").toString());
        }
    }

    @SpirePatch(cls="communicationmod.CommunicationMod", method="getRunOnGameStartOption")
    public static class Start {
        public static boolean Postfix(boolean __result) { return true; }
    }

    @SpirePatch(cls="communicationmod.CommunicationMod", method="getSubprocessCommand")
    public static class Command {
        public static String[] Postfix(String[] __result) {
            return new String[]{python().toString(), "-I", "-B", "-X", "utf8",
                root.resolve("connect.py").toString(), String.valueOf(port), Charset.defaultCharset().name()};
        }
    }

    @SpirePatch(cls="communicationmod.CommunicationMod", method="getInitializationTimeoutOption")
    public static class Timeout {
        public static long Postfix(long __result) { return Math.max(60L, __result); }
    }

    @SpirePatch(cls="communicationmod.CommunicationMod", method="getVerbosityOption")
    public static class Quiet {
        public static boolean Postfix(boolean __result) { return false; }
    }

    @SpirePatch(cls="communicationmod.GameStateConverter", method="getGameState")
    public static class Standard {
        private static WeakReference<Object> player = new WeakReference<>(null);
        public static void Prefix() {
            if (player.get() != AbstractDungeon.player) {
                selfsts.bridge.Advisor.autoplay = false;
                player = new WeakReference<Object>(AbstractDungeon.player);
            }
        }
        public static HashMap<String,Object> Postfix(HashMap<String,Object> __result) {
            __result.put("ingame_standard", !Settings.isDailyRun && !Settings.isTrial && !Settings.isEndless);
            __result.put("ingame_language", String.valueOf(Settings.language));
            return __result;
        }
    }
}
