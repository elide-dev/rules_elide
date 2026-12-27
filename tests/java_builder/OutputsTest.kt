package elide.java.builder

import java.io.File
import java.nio.file.Files
import java.util.zip.ZipEntry
import java.util.zip.ZipFile
import java.util.zip.ZipOutputStream
import kotlin.test.Test
import kotlin.test.assertContentEquals
import kotlin.test.assertEquals

class OutputsTest {
    private fun jar(file: File, time: Long) {
        ZipOutputStream(file.outputStream()).use { out ->
            out.putNextEntry(ZipEntry("META-INF/").apply { this.time = time }); out.closeEntry()
            out.putNextEntry(ZipEntry("a/A.class").apply { this.time = time }); out.write(byteArrayOf(1, 2, 3)); out.closeEntry()
        }
    }

    @Test fun normalizedJarsAreByteIdentical() {
        val dir = Files.createTempDirectory("outputs").toFile()
        val a = File(dir, "a.jar").also { jar(it, 1_700_000_000_000) }
        val b = File(dir, "b.jar").also { jar(it, 1_800_000_000_000) }
        Outputs.normalizeJar(a.path)
        Outputs.normalizeJar(b.path)
        assertContentEquals(a.readBytes(), b.readBytes())
        ZipFile(a).use { zip ->
            assertEquals(listOf("META-INF/", "a/A.class"), zip.entries().toList().map { it.name })
            assertContentEquals(byteArrayOf(1, 2, 3), zip.getInputStream(zip.getEntry("a/A.class")).readBytes())
            assertEquals(2010, zip.getEntry("a/A.class").timeLocal.year)
        }
    }

    @Test fun headerJarsAreSortedReproducibleAndMayBeEmpty() {
        val dir = Files.createTempDirectory("headers").toFile()
        try {
            val headers = File(dir, "headers").apply { mkdirs() }
            val jar = File(dir, "out.jar")
            Outputs.writeTreeJar(headers, jar.path)
            ZipFile(jar).use { assertEquals(0, it.size()) }
            File(headers, "Z.h").writeText("Z")
            val a = File(headers, "A.h").apply { writeText("A") }
            Outputs.writeTreeJar(headers, jar.path)
            val first = jar.readBytes()
            a.setLastModified(1_700_000_000_000)
            Outputs.writeTreeJar(headers, jar.path)
            assertContentEquals(first, jar.readBytes())
            ZipFile(jar).use { zip ->
                assertEquals(listOf("A.h", "Z.h"), zip.entries().toList().map { it.name })
                assertEquals("A", zip.getInputStream(zip.getEntry("A.h")).reader().readText())
            }
        } finally {
            dir.deleteRecursively()
        }
    }
}
