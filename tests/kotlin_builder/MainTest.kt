package elide.kotlin.builder

import java.nio.file.Files
import java.util.zip.ZipEntry
import java.util.zip.ZipFile
import java.util.zip.ZipOutputStream
import kotlin.test.Test
import kotlin.test.assertContentEquals
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertTrue

class MainTest {
    @Test fun coverageKeepsFastRouteAndPackagesOriginalClasses() {
        for (enabled in listOf(false, true, false)) {
            val request = Flagfile.parse(listOf("--instrument_coverage", enabled.toString()))
            assertEquals(enabled, request.instrumentCoverage)
            assertEquals(Route.FAST, Router.route(request, nativeTools = true).route)
        }
        val jar = Files.createTempFile("coverage", ".jar").toFile()
        val name = "elide/kotlin/builder/MainTest.class"
        val bytes = checkNotNull(javaClass.getResourceAsStream("/$name")).use { it.readBytes() }
        try {
            ZipOutputStream(jar.outputStream()).use {
                it.putNextEntry(ZipEntry(name))
                it.write(bytes)
                it.closeEntry()
            }
            Coverage.instrument(jar, listOf("tests/MainTest.kt"))
            ZipFile(jar).use { zip ->
                fun read(path: String) = zip.getInputStream(zip.getEntry(path)).use { it.readBytes() }
                assertFalse(bytes.contentEquals(read(name)))
                assertContentEquals(bytes, read("$name.uninstrumented"))
                assertEquals("tests/MainTest.kt", read(jar.name + "-paths-for-coverage.txt").decodeToString().trim())
            }
        } finally {
            jar.delete()
        }
    }

    @Test fun splitsConfigFromRest() {
        val (cfg, rest) = Main.splitConfig(listOf(
            "--elide=/bin/elide", "--fallback_builder=/bin/stock", "--flagfile=/tmp/f"))
        assertEquals("/bin/elide", cfg.elide)
        assertEquals("/bin/stock", cfg.fallback)
        assertFalse(cfg.resident, "resident must default off without --resident_worker")
        assertEquals(listOf("--flagfile=/tmp/f"), rest)
    }

    @Test fun residentWorkerFlagOptsIn() {
        val (cfg, rest) = Main.splitConfig(listOf(
            "--elide=/bin/elide", "--resident_worker", "--flagfile=/tmp/f"))
        assertTrue(cfg.resident, "--resident_worker must set Config.resident")
        // The flag is consumed as config, not forwarded as a per-request work arg.
        assertFalse("--resident_worker" in rest, "--resident_worker must not leak into rest")
        assertEquals(listOf("--flagfile=/tmp/f"), rest)
    }

    @Test fun workerRecordFlagCapturesPath() {
        val (cfg, rest) = Main.splitConfig(listOf(
            "--elide=/bin/elide", "--worker_record=/tmp/cap.bin", "--flagfile=/tmp/f"))
        assertEquals("/tmp/cap.bin", cfg.record, "--worker_record=<path> must set Config.record")
        assertEquals(listOf("--flagfile=/tmp/f"), rest, "--worker_record must not leak into rest")
    }

    @Test fun quietPluginRewriteFlagOptsIn() {
        val (cfg, rest) = Main.splitConfig(listOf(
            "--elide=/bin/elide", "--quiet_plugin_rewrite", "--flagfile=/tmp/f"))
        assertTrue(cfg.quietPluginRewrite, "--quiet_plugin_rewrite must set Config.quietPluginRewrite")
        assertFalse("--quiet_plugin_rewrite" in rest, "--quiet_plugin_rewrite must not leak into rest")
    }

    @Test fun quietPluginRewriteDefaultsToWarn() {
        val (cfg, _) = Main.splitConfig(listOf("--elide=/bin/elide", "--flagfile=/tmp/f"))
        assertFalse(cfg.quietPluginRewrite, "warn (quiet off) by default")
    }
    @Test fun nativeToolsIsAnExplicitStartupSetting() {
        val (cfg, rest) = Main.splitConfig(listOf("--native_tools", "--flagfile=f"))
        assertTrue(cfg.nativeTools)
        assertEquals(listOf("--flagfile=f"), rest)
        assertFalse(Main.splitConfig(emptyList()).first.nativeTools)
    }

    @Test fun residentWorkersSetsThePoolLimit() {
        val (cfg, rest) = Main.splitConfig(listOf("--resident_worker", "--resident_workers=3", "--flagfile=f"))
        assertEquals(3, cfg.residentWorkers)
        assertEquals(listOf("--flagfile=f"), rest)
        assertEquals(0, Main.splitConfig(listOf("--resident_worker")).first.residentWorkers, "0 lets the shim pick")
    }
}
